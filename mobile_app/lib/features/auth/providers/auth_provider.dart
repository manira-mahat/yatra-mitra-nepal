import 'package:flutter/foundation.dart';

import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../../../services/storage_service.dart';
import '../model/auth_session.dart';
import '../repository/auth_repository.dart';

class AuthProvider extends ChangeNotifier {
  final AuthRepository repository;

  AuthSession? _session;
  bool _isInitialized = false;
  bool _isLoading = false;
  String? _error;

  AuthProvider({
    required StorageService storage,
    required ApiService api,
  }) : repository = AuthRepository(storage: storage, api: api);

  AuthSession? get session => _session;
  bool get isInitialized => _isInitialized;
  bool get isAuthenticated => _session != null;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Future<void> bootstrap() async {
    try {
      _session = await repository.restoreSession();
    } on ApiException catch (error) {
      _error = error.message;
      _session = null;
    } catch (_) {
      _session = null;
    }
    _isInitialized = true;
    notifyListeners();
  }

  Future<bool> login({
    required String email,
    required String password,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      _session = await repository.login(email: email, password: password);
      _isLoading = false;
      notifyListeners();
      return true;
    } on ApiException catch (error) {
      _error = error.message;
      _isLoading = false;
      notifyListeners();
      return false;
    } catch (_) {
      _error = 'Unable to sign in.';
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }

  Future<void> logout() async {
    await repository.logout();
    _session = null;
    notifyListeners();
  }

  Future<bool> register({
    required String email,
    required String fullName,
    required String password,
    required String passwordConfirm,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      _session = await repository.register(
        email: email,
        fullName: fullName,
        password: password,
        passwordConfirm: passwordConfirm,
      );
      _isLoading = false;
      notifyListeners();
      return true;
    } on ApiException catch (error) {
      _error = error.message;
      _isLoading = false;
      notifyListeners();
      return false;
    } catch (_) {
      _error = 'Unable to create account.';
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }

  Future<bool> updateProfile(Map<String, dynamic> data) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      final user = await repository.updateProfile(data);
      if (_session != null) {
        _session = AuthSession(token: _session!.token, user: user);
      }
      _isLoading = false;
      notifyListeners();
      return true;
    } on ApiException catch (error) {
      _error = error.message;
      _isLoading = false;
      notifyListeners();
      return false;
    } catch (_) {
      _error = 'Unable to update profile.';
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }
}
