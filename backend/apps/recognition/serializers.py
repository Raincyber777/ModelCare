from rest_framework import serializers

from .models import BehaviorCategory, ModelRegistry, RecognitionEvent


class BehaviorCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BehaviorCategory
        fields = ['code', 'index', 'name', 'state', 'description', 'origin']


class RecognitionEventSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    categoryCode = serializers.CharField(source='category.code', read_only=True)
    categoryName = serializers.CharField(source='category.name', read_only=True)
    startedAt = serializers.DateTimeField(source='started_at')
    endedAt = serializers.DateTimeField(source='ended_at', allow_null=True, required=False)
    durationSec = serializers.IntegerField(source='duration_sec', allow_null=True, required=False)
    sourceId = serializers.SerializerMethodField()
    sourceName = serializers.SerializerMethodField()
    area = serializers.SerializerMethodField()
    audioEventIds = serializers.SerializerMethodField()
    modelVersion = serializers.CharField(source='model_version', required=False)

    class Meta:
        model = RecognitionEvent
        fields = [
            'id',
            'categoryCode',
            'categoryName',
            'confidence',
            'startedAt',
            'endedAt',
            'durationSec',
            'sourceId',
            'sourceName',
            'area',
            'audioEventIds',
            'status',
            'modelVersion',
            'origin',
            'note',
        ]

    def get_sourceId(self, obj: RecognitionEvent):
        return str(obj.source_id) if obj.source_id else None

    def get_sourceName(self, obj: RecognitionEvent):
        return obj.source.name if obj.source else '未关联视频源'

    def get_area(self, obj: RecognitionEvent):
        return obj.source.area if obj.source else '—'

    def get_audioEventIds(self, obj: RecognitionEvent):
        return [str(item.id) for item in obj.audio_events.all()]


class ModelRegistrySerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    fileState = serializers.CharField(source='file_state')
    loadState = serializers.CharField(source='load_state')
    sizeMb = serializers.FloatField(source='size_mb', allow_null=True, required=False)
    updatedAt = serializers.DateTimeField(source='updated_at', read_only=True)

    class Meta:
        model = ModelRegistry
        fields = [
            'id',
            'kind',
            'name',
            'version',
            'format',
            'fileState',
            'loadState',
            'runtime',
            'sizeMb',
            'enabled',
            'description',
            'origin',
            'updatedAt',
        ]
