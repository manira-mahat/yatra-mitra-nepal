from django.db.models import Q
from rest_framework import filters, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .algorithms import haversine_distance
from .models import Destination, RouteStop, TrekkingRoute
from .serializers import (
    DestinationSerializer,
    RouteStopSerializer,
    TrekkingRouteSerializer,
)


class AdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_staff


class DestinationViewSet(viewsets.ModelViewSet):
    queryset = Destination.objects.prefetch_related('routes__stops').all()
    serializer_class = DestinationSerializer
    permission_classes = [AdminOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'district_or_region', 'difficulty', 'description']
    ordering_fields = ['estimated_budget', 'estimated_duration', 'elevation']

    def get_queryset(self):
        queryset = super().get_queryset()
        region = self.request.query_params.get('region')
        difficulty = self.request.query_params.get('difficulty')
        budget = self.request.query_params.get('budget')
        duration = self.request.query_params.get('duration')
        if region:
            queryset = queryset.filter(district_or_region__icontains=region)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        if budget:
            queryset = queryset.filter(estimated_budget__lte=budget)
        if duration:
            queryset = queryset.filter(estimated_duration__lte=duration)
        name = self.request.query_params.get('name')
        if name:
            queryset = queryset.filter(name__icontains=name)
        return queryset

    @action(detail=False, methods=['get'], url_path='search')
    def search_destinations(self, request):
        query = request.query_params.get('q', '')
        queryset = self.get_queryset().filter(
            Q(name__icontains=query)
            | Q(district_or_region__icontains=query)
        )
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(
                DestinationSerializer(page, many=True).data
            )
        return Response(DestinationSerializer(queryset, many=True).data)

    @action(detail=True, methods=['get'], url_path='routes')
    def destination_routes(self, request, pk=None):
        destination = self.get_object()
        return Response(
            TrekkingRouteSerializer(destination.routes.prefetch_related('stops'), many=True).data
        )


class TrekkingRouteViewSet(viewsets.ModelViewSet):
    queryset = TrekkingRoute.objects.select_related('destination').prefetch_related('stops')
    serializer_class = TrekkingRouteSerializer
    permission_classes = [AdminOrReadOnly]

    @action(detail=True, methods=['get'], url_path='stops')
    def route_stops(self, request, pk=None):
        route = self.get_object()
        return Response(RouteStopSerializer(route.stops.all(), many=True).data)


class RouteStopViewSet(viewsets.ModelViewSet):
    queryset = RouteStop.objects.select_related('route').all()
    serializer_class = RouteStopSerializer
    permission_classes = [AdminOrReadOnly]
