import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;

const String _baseUrl = 'http://192.168.1.171:8000/api';
const String _fallbackUrl = 'http://192.168.1.171:8000/api';

class ApiException implements Exception {
  const ApiException(this.message, {this.statusCode});
  final String message;
  final int? statusCode;

  @override
  String toString() => message;
}

class ApiClient {
  static Future<Map<String, dynamic>> post(
    String path,
    Map<String, dynamic> body, {
    String? token,
  }) async {
    return _withFallback((baseUrl) => _post(baseUrl, path, body, token: token));
  }

  static Future<Map<String, dynamic>> get(String path, {String? token}) async {
    return _withFallback((baseUrl) => _get(baseUrl, path, token: token));
  }

  static Future<Map<String, dynamic>> patch(
    String path,
    Map<String, dynamic> body, {
    String? token,
  }) async {
    return _withFallback(
      (baseUrl) => _patch(baseUrl, path, body, token: token),
    );
  }

  // Tries _baseUrl first; on a network-level failure retries with _fallbackUrl.
  static Future<Map<String, dynamic>> _withFallback(
    Future<Map<String, dynamic>> Function(String baseUrl) call,
  ) async {
    try {
      return await call(_baseUrl);
    } on SocketException {
      return call(_fallbackUrl);
    } on TimeoutException {
      return call(_fallbackUrl);
    }
  }

  static Future<Map<String, dynamic>> _post(
    String baseUrl,
    String path,
    Map<String, dynamic> body, {
    String? token,
  }) async {
    final response = await http
        .post(
          Uri.parse('$baseUrl$path'),
          headers: _headers(token),
          body: jsonEncode(body),
        )
        .timeout(const Duration(seconds: 15));
    return _handleResponse(response);
  }

  static Future<Map<String, dynamic>> _get(
    String baseUrl,
    String path, {
    String? token,
  }) async {
    final response = await http
        .get(Uri.parse('$baseUrl$path'), headers: _headers(token))
        .timeout(const Duration(seconds: 15));
    return _handleResponse(response);
  }

  static Future<Map<String, dynamic>> _patch(
    String baseUrl,
    String path,
    Map<String, dynamic> body, {
    String? token,
  }) async {
    final response = await http
        .patch(
          Uri.parse('$baseUrl$path'),
          headers: _headers(token),
          body: jsonEncode(body),
        )
        .timeout(const Duration(seconds: 15));
    return _handleResponse(response);
  }

  static Map<String, String> _headers(String? token) => {
    'Content-Type': 'application/json',
    if (token != null) 'Authorization': 'Token $token',
  };

  static Map<String, dynamic> _handleResponse(http.Response response) {
    final body = jsonDecode(response.body) as Map<String, dynamic>;
    if (response.statusCode >= 200 && response.statusCode < 300) {
      return body;
    }

    // DRF validation errors come back as {"field": ["msg"]} or {"non_field_errors": ["msg"]}
    final detail = _extractError(body);
    throw ApiException(detail, statusCode: response.statusCode);
  }

  static String _extractError(Map<String, dynamic> body) {
    if (body.containsKey('detail')) return body['detail'] as String;
    if (body.containsKey('non_field_errors')) {
      final errors = body['non_field_errors'];
      if (errors is List && errors.isNotEmpty) return errors.first.toString();
    }
    for (final value in body.values) {
      if (value is List && value.isNotEmpty) return value.first.toString();
      if (value is String) return value;
    }
    return 'Something went wrong. Please try again.';
  }
}
