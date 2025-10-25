from channels.generic.websocket import AsyncWebsocketConsumer
import json
import base64
import numpy as np
import cv2
from asgiref.sync import sync_to_async
from django.shortcuts import get_object_or_404
from exams.models import ExamSession
from .models import ProctorFrame, Warning
from .ai_services import ProctoringEngine
import logging

logger = logging.getLogger(__name__)


class MonitoringConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time proctoring monitoring"""
    
    async def connect(self):
        """Handle WebSocket connection"""
        self.session_id = self.scope['url_route']['kwargs']['session_id']
        self.room_group_name = f'monitoring_{self.session_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        logger.info(f"WebSocket connected for session {self.session_id}")
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        
        logger.info(f"WebSocket disconnected for session {self.session_id}")
    
    async def receive(self, text_data):
        """Receive message from WebSocket"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'frame_data':
                await self.handle_frame_data(data)
            elif message_type == 'security_event':
                await self.handle_security_event(data)
            elif message_type == 'heartbeat':
                await self.send(text_data=json.dumps({
                    'type': 'heartbeat_ack',
                    'timestamp': data.get('timestamp')
                }))
        
        except Exception as e:
            logger.error(f"Error receiving WebSocket message: {e}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))
    
    async def handle_frame_data(self, data):
        """Handle incoming video frame data"""
        try:
            frame_data = data.get('frame')
            frame_number = data.get('frame_number', 0)
            audio_data = data.get('audio')
            
            # Process frame in background
            result = await self.analyze_frame_async(frame_data, frame_number, audio_data)
            
            # Send result back to client
            await self.send(text_data=json.dumps({
                'type': 'analysis_result',
                'frame_number': frame_number,
                'result': result
            }))
            
            # Broadcast to group if there are violations
            if result.get('has_violations'):
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'violation_alert',
                        'data': result
                    }
                )
        
        except Exception as e:
            logger.error(f"Error handling frame data: {e}")
    
    async def handle_security_event(self, data):
        """Handle browser security events"""
        try:
            event_type = data.get('event')
            
            await self.update_session_security(event_type)
            
            await self.send(text_data=json.dumps({
                'type': 'security_event_ack',
                'event': event_type
            }))
        
        except Exception as e:
            logger.error(f"Error handling security event: {e}")
    
    @sync_to_async
    def analyze_frame_async(self, frame_data, frame_number, audio_data):
        """Analyze frame asynchronously"""
        try:
            # Get session
            session = ExamSession.objects.get(id=self.session_id)
            
            if session.status != 'IN_PROGRESS':
                return {'error': 'Session not in progress'}
            
            # Decode image
            image_bytes = base64.b64decode(frame_data.split(',')[1] if ',' in frame_data else frame_data)
            nparr = np.frombuffer(image_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Decode audio if present
            audio_array = None
            if audio_data:
                audio_bytes = base64.b64decode(audio_data.split(',')[1] if ',' in audio_data else audio_data)
                audio_array = np.frombuffer(audio_bytes, dtype=np.float32)
            
            # Analyze frame
            engine = ProctoringEngine()
            results = engine.analyze_frame(image, audio_array)
            
            # Save frame data
            proctor_frame = ProctorFrame.objects.create(
                session=session,
                frame_number=frame_number,
                faces_detected=results.get('faces_count', 0),
                face_confidence=results.get('avg_confidence', 0.0),
                gaze_deviation_angle=results.get('gaze_deviation', 0.0),
                looking_away=results.get('looking_away', False),
                head_pose_yaw=results.get('head_pose', {}).get('yaw', 0.0),
                head_pose_pitch=results.get('head_pose', {}).get('pitch', 0.0),
                prohibited_objects=results.get('prohibited_objects', []),
                audio_level=results.get('audio_level', 0.0),
                voice_detected=results.get('voice_detected', False),
                multiple_voices=results.get('multiple_voices', False),
                low_light=results.get('low_light', False),
                background_noise=results.get('background_noise', False),
            )
            
            # Create warnings for violations
            for violation in results.get('violations', []):
                Warning.objects.create(
                    session=session,
                    frame=proctor_frame,
                    warning_type=violation['type'],
                    severity=violation['severity'],
                    description=violation['description'],
                    metadata=results
                )
                session.warnings_count += 1
            
            session.save()
            
            return {
                'has_violations': results.get('has_violations', False),
                'violations': results.get('violations', []),
                'warnings_count': session.warnings_count,
                'max_warnings': session.exam.max_warnings_allowed
            }
        
        except Exception as e:
            logger.error(f"Error in analyze_frame_async: {e}")
            return {'error': str(e)}
    
    @sync_to_async
    def update_session_security(self, event_type):
        """Update session security counters"""
        session = ExamSession.objects.get(id=self.session_id)
        
        if event_type == 'tab_switch':
            session.tab_switch_count += 1
        elif event_type == 'window_blur':
            session.window_blur_count += 1
        elif event_type == 'fullscreen_exit':
            session.fullscreen_exit_count += 1
        
        session.save()
    
    async def violation_alert(self, event):
        """Send violation alert to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'violation',
            'data': event['data']
        }))
