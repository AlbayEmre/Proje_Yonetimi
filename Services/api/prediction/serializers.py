from rest_framework import serializers

class PredictSerializer(serializers.Serializer):
    price = serializers.FloatField()
    rating = serializers.FloatField()
    comments = serializers.IntegerField()
    seller_score = serializers.FloatField()
