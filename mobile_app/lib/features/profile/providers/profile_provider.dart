import 'package:flutter/foundation.dart';
import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/profile_repository.dart';

class ProfileProvider extends ChangeNotifier {
  final ProfileRepository? repository;
  bool _isLoading = false;

  bool get isLoading => _isLoading;
  String? error;
  Map<String, dynamic>? user;

  ProfileProvider([ApiService? api])
      : repository = api == null ? null : ProfileRepository(api);

  void setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }

  Future<void> load() async {
    if (repository == null) return;
    _isLoading = true;
    notifyListeners();
    try {
      user = await repository!.load();
    } on ApiException catch (exception) {
      error = exception.message;
    } catch (_) {
      error = 'Unable to load profile.';
    }
    _isLoading = false;
    notifyListeners();
  }
}
