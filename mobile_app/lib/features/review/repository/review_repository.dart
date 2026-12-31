import '../../../services/api_service.dart';
import '../api_provider/review_api_provider.dart';

class ReviewRepository {
  final ReviewApiProvider apiProvider;

  ReviewRepository(ApiService api) : apiProvider = ReviewApiProvider(api);

  Future<dynamic> load({int? travelPlanId}) =>
      apiProvider.list(travelPlanId: travelPlanId);
  Future<void> submit({
    required int travelPlanId,
    required int rating,
    required String feedback,
  }) =>
      apiProvider.submit(
        travelPlanId: travelPlanId,
        rating: rating,
        feedback: feedback,
      );
}
