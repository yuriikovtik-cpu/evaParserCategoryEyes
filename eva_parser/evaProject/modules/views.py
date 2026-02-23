from django.http import Http404
from rest_framework.response import Response
from rest_framework import views
from .parser import get_content
from .serializers import DiscountSerializer
from .models import Discount


class ToolAPIView(views.APIView):
    def post(self,request):
        product = get_content(request)
        return Response(product)

class ToolListAPIView(views.APIView):
    def get(self,request):
        tools = Discount.objects.all()
        serializer = DiscountSerializer(tools, many=True)
        return Response(serializer.data)

class ToolRetrieveAPIView(views.APIView):
    def get(self, request, id):

        if Discount.objects.filter(id=id).exists():
            tools = Discount.objects.get(id=id)
            serializer = DiscountSerializer(tools)
            return Response(serializer.data)
        else:
            raise Http404