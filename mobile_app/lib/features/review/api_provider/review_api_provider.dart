import '../../../services/api_service.dart';

class ReviewApiProvider {
  final ApiService api;

  ReviewApiProvider(this.api);

  Future<dynamic> list({int? travelPlanId}) async =>
      (await api.get<dynamic>(
        '/reviews/',
        queryParameters: travelPlanId == null
            ? null
            : {'travel_plan': travelPlanId},
      )).data;

  Future<void> submit({
    required int travelPlanId,
    required int rating,
    required String feedback,
  }) =>
      api.post('/reviews/', data: {
        'travel_plan': travelPlanId,
        'rating': rating,
        'feedback': feedback,
      });
}
