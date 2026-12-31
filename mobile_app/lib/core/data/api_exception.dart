import 'package:dio/dio.dart';

class ApiException implements Exception {
  final String message;
  final int? statusCode;
  final dynamic errors;

  const ApiException(this.message, {this.statusCode, this.errors});

  factory ApiException.fromDio(DioException error) {
    final response = error.response;
    if (error.type == DioExceptionType.connectionTimeout ||
        error.type == DioExceptionType.receiveTimeout ||
        error.type == DioExceptionType.sendTimeout ||
        error.type == DioExceptionType.connectionError) {
      return const ApiException(
        'Unable to connect to the server. Check your connection.',
      );
    }

    if (response?.data is Map) {
      final data = response!.data as Map;
      final detail = data['detail'] ?? data['message'];
      if (detail is String) {
        return ApiException(
          detail,
          statusCode: response.statusCode,
          errors: data,
        );
      }
      return ApiException(
        'Please correct the highlighted fields.',
        statusCode: response.statusCode,
        errors: data,
      );
    }

    return ApiException(
      'The server returned an unexpected response.',
      statusCode: response?.statusCode,
    );
  }

  @override
  String toString() => message;
}
