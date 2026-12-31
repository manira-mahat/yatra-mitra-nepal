import '../../../services/api_service.dart';
import '../api_provider/budget_api_provider.dart';

class BudgetRepository {
  final BudgetApiProvider apiProvider;

  BudgetRepository(ApiService api) : apiProvider = BudgetApiProvider(api);

  Future<Map<String, dynamic>> calculate(
    int people,
    Map<String, dynamic> expenses,
  ) =>
      apiProvider.calculate(people, expenses);
}
