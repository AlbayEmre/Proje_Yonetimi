from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import PredictSerializer
import joblib

MODEL_PATH = "MODEL_PATH"

class PredictView(APIView):
    def post(self, request):
        serializer = PredictSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        model = joblib.load(MODEL_PATH)

        X = [[
            serializer.validated_data["price"],
            serializer.validated_data["rating"],
            serializer.validated_data["comments"],
            serializer.validated_data["seller_score"]
        ]]

        prediction = model.predict(X)[0]

        return Response({
            "predicted_value": float(prediction)
        })
