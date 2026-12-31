import 'package:dio/dio.dart';

import '../config/api_config.dart';
import '../core/data/api_exception.dart';
import 'storage_service.dart';

class ApiService {
  final StorageService storage;
  final Dio dio;

  ApiService({required this.storage, Dio? dio})
      : dio = dio ??
            Dio(
              BaseOptions(
                baseUrl: ApiConfig.baseUrl,
                connectTimeout: ApiConfig.connectTimeout,
                receiveTimeout: ApiConfig.receiveTimeout,
                headers: {'Accept': 'application/json'},
              ),
            ) {
    this.dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await storage.readToken();
          if (token != null && token.isNotEmpty) {
            options.headers['Authorization'] = 'Token $token';
          }
          handler.next(options);
        },
        onError: (error, handler) {
          if (error.response?.statusCode == 401) {
            storage.removeToken();
          }
          handler.next(error);
        },
      ),
    );
  }

  Future<Response<T>> get<T>(
    String path, {
    Map<String, dynamic>? queryParameters,
  }) =>
      _execute(() => dio.get<T>(
            path,
            queryParameters: queryParameters,
          ));

  Future<Response<T>> post<T>(String path, {dynamic data}) =>
      _execute(() => dio.post<T>(path, data: data));

  Future<Response<T>> put<T>(String path, {dynamic data}) =>
      _execute(() => dio.put<T>(path, data: data));

  Future<Response<T>> patch<T>(String path, {dynamic data}) =>
      _execute(() => dio.patch<T>(path, data: data));

  Future<Response<T>> delete<T>(String path) =>
      _execute(() => dio.delete<T>(path));

  Future<Response<T>> _execute<T>(
    Future<Response<T>> Function() request,
  ) async {
    try {
      return await request();
    } on DioException catch (error) {
      throw ApiException.fromDio(error);
    }
  }
}
