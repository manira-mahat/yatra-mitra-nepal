import '../../../services/api_service.dart';

class BudgetApiProvider {
  final ApiService api;

  BudgetApiProvider(this.api);

  Future<Map<String, dynamic>> calculate(
    int people,
    Map<String, dynamic> expenses,
  ) async =>
      (await api.post<Map<String, dynamic>>(
        '/budgets/calculate/',
        data: {'number_of_people': people, 'expenses': expenses},
      )).data ?? {};
}
