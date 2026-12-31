import 'package:flutter/foundation.dart';
import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/budget_repository.dart';

class BudgetProvider extends ChangeNotifier {
  final BudgetRepository? repository;
  bool _isLoading = false;

  bool get isLoading => _isLoading;
  Map<String, dynamic>? result;
  String? error;

  BudgetProvider([ApiService? api])
      : repository = api == null ? null : BudgetRepository(api);

  void setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }

  Future<void> calculate({
    required int people,
    required Map<String, dynamic> expenses,
  }) async {
    if (repository == null) return;
    _isLoading = true;
    error = null;
    notifyListeners();
    try {
      result = await repository!.calculate(people, expenses);
    } on ApiException catch (exception) {
      error = exception.message;
    } catch (_) {
      error = 'Unable to calculate budget.';
    }
    _isLoading = false;
    notifyListeners();
  }
}
