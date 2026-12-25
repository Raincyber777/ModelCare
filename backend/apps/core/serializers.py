from rest_framework import serializers

from .models import CacheState, SyncBatch


class CacheStateSerializer(serializers.ModelSerializer):
    autoResume = serializers.BooleanField(source='auto_resume', read_only=True)
    networkState = serializers.CharField(source='network_state', read_only=True)
    cachedRecords = serializers.IntegerField(source='cached_records', read_only=True)
    cachedBytes = serializers.IntegerField(source='cached_bytes', read_only=True)
    capacityBytes = serializers.IntegerField(source='capacity_bytes', read_only=True)
    pendingUpload = serializers.IntegerField(source='pending_upload', read_only=True)
    uploadedToday = serializers.IntegerField(source='uploaded_today', read_only=True)
    failedCount = serializers.IntegerField(source='failed_count', read_only=True)
    lastSyncAt = serializers.DateTimeField(source='last_sync_at', read_only=True)

    class Meta:
        model = CacheState
        fields = [
            'autoResume',
            'networkState',
            'cachedRecords',
            'cachedBytes',
            'capacityBytes',
            'pendingUpload',
            'uploadedToday',
            'failedCount',
            'lastSyncAt',
            'origin',
        ]


class SyncBatchSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='batch_id', read_only=True)
    recordCount = serializers.IntegerField(source='record_count', read_only=True)
    sizeBytes = serializers.IntegerField(source='size_bytes', read_only=True)
    createdAt = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = SyncBatch
        fields = ['id', 'recordCount', 'sizeBytes', 'state', 'attempts', 'error', 'origin', 'createdAt']
