"""生成演示数据：python manage.py seed_demo

所有写入记录 origin='demo'，与真实推理数据区分。
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.audio.models import AudioEvent, AudioInput
from apps.core.models import CacheState, SyncBatch
from apps.devices.models import EdgeDevice
from apps.recognition.models import BehaviorCategory, ModelRegistry, RecognitionEvent
from apps.video.models import VideoSource

CATEGORIES = [
    ('assist_feeding', 1, '协助进食', 'configured', '识别进餐过程中的喂食、递送餐具等动作。'),
    ('assist_drinking', 2, '协助饮水', 'configured', '与「水声」音频事件联动判断饮水行为。'),
    ('reposition', 3, '体位调整', 'configured', '翻身、坐起、移位等体位变换动作。'),
    ('call_response', 4, '呼叫响应', 'configured', '与「呼叫」音频事件关联的响应行为。'),
] + [
    (f'slot-{i:02d}', i, f'类别 {i:02d}', 'unconfigured', '该类别尚未确认，保留槽位等待业务方配置。')
    for i in range(5, 13)
]

SOURCES = [
    ('起居厅 · 主视角', '东区一层 · 公共起居厅', 'rtsp://viewer:care2026@192.168.10.21:554/live/ch01', '1920×1080', 25, 'online'),
    ('餐厅 · 全景', '东区一层 · 餐厅', 'rtsp://viewer:care2026@192.168.10.22:554/live/ch02', '1920×1080', 25, 'online'),
    ('二层走廊 · 东段', '东区二层 · 走廊', 'rtsp://viewer:care2026@192.168.10.23:554/live/ch03', '1280×720', 20, 'online'),
    ('康复活动室', '东区二层 · 康复活动室', 'rtsp://viewer:care2026@192.168.10.24:554/live/ch04', '1280×720', 9, 'degraded'),
    ('浴室前室', '东区二层 · 浴室前室', 'rtsp://viewer:care2026@192.168.10.25:554/live/ch05', '1280×720', 0, 'offline'),
    ('201 双人间', '东区二层 · 201 房间', 'rtsp://viewer:care2026@192.168.10.26:554/live/ch06', '1280×720', 25, 'online'),
    ('护理站通道', '东区一层 · 护理站', 'rtsp://viewer:care2026@192.168.10.27:554/live/ch07', '1920×1080', 0, 'connecting'),
    ('户外连廊', '东区 · 户外连廊', 'rtsp://viewer:care2026@192.168.10.28:554/live/ch08', '1280×720', 20, 'online'),
]

EVENT_SEEDS = [
    ('assist_feeding', 0.94, 6, 512, 1, 'confirmed', None),
    ('call_response', 0.89, 14, 96, 2, 'review', 'call'),
    ('assist_drinking', 0.87, 22, 74, 0, 'confirmed', 'water'),
    ('reposition', 0.91, 35, 188, 4, 'confirmed', None),
    ('assist_feeding', 0.76, 48, 340, 1, 'review', None),
    ('reposition', 0.66, 63, 121, 4, 'invalid', None),
    ('assist_drinking', 0.93, 82, 65, 0, 'confirmed', 'water'),
    ('call_response', 0.84, 96, 143, 2, 'confirmed', 'call'),
    ('assist_feeding', 0.90, 118, 468, 1, 'confirmed', None),
    ('reposition', 0.95, 142, 205, 4, 'confirmed', None),
    ('assist_drinking', 0.71, 168, 58, 6, 'review', 'water'),
    ('call_response', 0.88, 191, 84, 2, 'confirmed', 'call'),
    ('assist_feeding', 0.92, 226, 396, 1, 'confirmed', None),
    ('reposition', 0.81, 268, 162, 4, 'review', None),
    ('assist_drinking', 0.90, 302, 71, 0, 'confirmed', 'water'),
    ('call_response', 0.79, 344, 118, 2, 'review', 'impact'),
]


class Command(BaseCommand):
    help = '写入演示数据（全部标记 origin=demo）'

    def handle(self, *args, **options):
        now = timezone.now()

        # 演示登录账号：admin / demo
        from django.contrib.auth import get_user_model

        User = get_user_model()
        admin, _ = User.objects.update_or_create(
            username='admin',
            defaults={'is_staff': True, 'is_superuser': True, 'first_name': '系统管理员'},
        )
        admin.set_password('admin123')
        admin.save()
        demo, _ = User.objects.update_or_create(
            username='demo',
            defaults={'is_staff': False, 'first_name': '护理主管'},
        )
        demo.set_password('demo123')
        demo.save()
        User.objects.filter(username__in=['admin', 'demo']).update(is_active=True)

        for code, index, name, state, desc in CATEGORIES:
            BehaviorCategory.objects.update_or_create(
                code=code,
                defaults={'index': index, 'name': name, 'state': state, 'description': desc, 'origin': 'demo'},
            )

        sources = []
        for name, area, rtsp, resolution, fps, status in SOURCES:
            source, _ = VideoSource.objects.update_or_create(
                name=name,
                defaults={
                    'area': area,
                    'rtsp_url': rtsp,
                    'resolution': resolution,
                    'fps': fps,
                    'status': status,
                    'recognition_enabled': status in ('online', 'degraded'),
                    'latency_ms': 120 if status in ('online', 'degraded') else None,
                    'last_connected_at': now - timedelta(seconds=30) if status != 'offline' else now - timedelta(hours=3),
                    'origin': 'demo',
                    'note': '未执行真实 RTSP 握手',
                },
            )
            sources.append(source)

        EdgeDevice.objects.update_or_create(
            serial='CARE-EA-0001',
            defaults={
                'name': '边缘节点 · 东区护理站',
                'location': '东区一层 · 护理站设备柜',
                'status': 'online',
                'cpu_percent': 38,
                'memory_percent': 61,
                'inference_latency_ms': 132,
                'network': 'wired',
                'model_deploy_state': 'pending',
                'last_heartbeat_at': now - timedelta(seconds=12),
                'origin': 'demo',
            },
        )
        EdgeDevice.objects.update_or_create(
            serial='CARE-EA-0002',
            defaults={
                'name': '边缘节点 · 西区接入位',
                'location': '西区一层 · 弱电间',
                'status': 'provisioning',
                'network': 'disconnected',
                'model_deploy_state': 'none',
                'last_heartbeat_at': None,
                'origin': 'demo',
            },
        )

        audio_input, _ = AudioInput.objects.update_or_create(
            name='环境音频输入 · 待接入',
            defaults={'kind': '设备未配置', 'status': 'unconfigured', 'origin': 'demo'},
        )

        ModelRegistry.objects.all().delete()
        for kind, name, version, fmt, file_state, load_state, size, enabled, desc in [
            ('video', '照护行为识别 · 基础模型', 'v0.9.2', 'ONNX', 'verified', 'loaded', 46.8, True, '照护行为识别基础模型。'),
            ('video', '体位与移位辅助检测', 'v0.4.0', 'PyTorch', 'verified', 'unloaded', 112.3, False, '等待在边缘节点完成部署后启用。'),
            ('video', '区域人员存在性检测', 'v0.2.1', 'ONNX', 'missing', 'failed', None, False, '模型文件缺失，无法加载。'),
            ('audio', '环境声音事件识别', 'v0.6.1', 'ONNX', 'verified', 'loaded', 18.4, True, '覆盖呼叫、水声、碰撞声三类事件。'),
            ('audio', '呼叫语音关键词', 'v0.3.3', 'ONNX', 'verified', 'unloaded', 9.2, False, '音频输入接入后方可启用。'),
        ]:
            ModelRegistry.objects.create(
                kind=kind,
                name=name,
                version=version,
                format=fmt,
                file_state=file_state,
                load_state=load_state,
                size_mb=size,
                enabled=enabled,
                description=desc,
                origin='demo',
            )

        RecognitionEvent.objects.all().delete()
        AudioEvent.objects.all().delete()
        for idx, (code, conf, minutes, duration, source_idx, status, audio_type) in enumerate(EVENT_SEEDS):
            category = BehaviorCategory.objects.get(code=code)
            started = now - timedelta(minutes=minutes)
            event = RecognitionEvent.objects.create(
                category=category,
                confidence=conf,
                started_at=started,
                ended_at=started + timedelta(seconds=duration),
                duration_sec=duration,
                source=sources[source_idx],
                status=status,
                model_version='care-vision v0.9.2',
                origin='demo',
            )
            if audio_type:
                AudioEvent.objects.create(
                    event_type=audio_type,
                    confidence=round(conf - 0.03, 2),
                    occurred_at=started,
                    input=audio_input,
                    linked_event=event,
                    status='confirmed' if conf >= 0.85 else 'review',
                    origin='demo',
                )

        CacheState.objects.all().delete()
        CacheState.objects.create(
            network_state='online',
            cached_records=1286,
            cached_bytes=195454566,
            capacity_bytes=2147483648,
            pending_upload=37,
            uploaded_today=1249,
            failed_count=2,
            last_sync_at=now - timedelta(minutes=2),
            auto_resume=True,
            origin='demo',
        )

        SyncBatch.objects.all().delete()
        for batch_id, records, size, state, attempts, error in [
            ('batch-2419', 37, 5347737, 'pending', 0, ''),
            ('batch-2418', 24, 3774873, 'uploaded', 1, ''),
            ('batch-2417', 18, 2621440, 'uploaded', 1, ''),
            ('batch-2415', 12, 1887437, 'failed', 3, '上行链路超时（10.4s），已进入自动重试队列'),
            ('batch-2414', 9, 1153433, 'failed', 2, '服务端返回 503，等待退避重试'),
        ]:
            SyncBatch.objects.create(
                batch_id=batch_id,
                record_count=records,
                size_bytes=size,
                state=state,
                attempts=attempts,
                error=error,
                origin='demo',
            )

        self.stdout.write(self.style.SUCCESS('演示数据已写入（origin=demo）。'))
