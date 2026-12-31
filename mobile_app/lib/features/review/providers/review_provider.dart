import 'package:flutter/foundation.dart';

import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/review_repository.dart';

class ReviewProvider extends ChangeNotifier {
  final ReviewRepository repository;
  List<Map<String, dynamic>> items = [];
  bool isLoading = false;
  String? error;

  ReviewProvider(ApiService api) : repository = ReviewRepository(api);

  Future<void> load({int? travelPlanId}) async {
    isLoading = true;
    notifyListeners();
    try {
      final data = await repository.load(travelPlanId: travelPlanId);
      items = data is Map
          ? (data['results'] as List?)?.cast<Map<String, dynamic>>() ?? []
          : data is List
              ? data.cast<Map<String, dynamic>>()
              : [];
    } on ApiException catch (exception) {
      error = exception.message;
    } catch (_) {
      error = 'Unable to load reviews.';
    }
    isLoading = false;
    notifyListeners();
  }

  Future<bool> submit({
    required int travelPlanId,
    required int rating,
    required String feedback,
  }) async {
    try {
      await repository.submit(
        travelPlanId: travelPlanId,
        rating: rating,
        feedback: feedback,
      );
      await load(travelPlanId: travelPlanId);
      return true;
    } on ApiException catch (exception) {
      error = exception.message;
      notifyListeners();
      return false;
    }
  }
}
