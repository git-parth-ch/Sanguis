import 'dart:convert';
import 'dart:async';
import 'dart:io' show Platform;
import 'package:flutter/foundation.dart' show kIsWeb, debugPrint;
import 'package:http/http.dart' as http;

/// Centralized API service for communicating with the Django backend.
/// Handles base URL detection, HTTP calls, error handling, and timeouts.
class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal();

  /// Base URL for the Django backend.
  ///
  /// For physical Android devices, run this command first:
  ///   adb reverse tcp:8000 tcp:8000
  /// This tunnels the phone's localhost:8000 to the PC's port 8000 via USB.
  String get baseUrl {
    if (kIsWeb) {
      return 'http://127.0.0.1:8000';
    } else if (Platform.isAndroid) {
      // With `adb reverse tcp:8000 tcp:8000`, the phone's 127.0.0.1
      // maps to the PC's localhost through the USB cable.
      return 'http://127.0.0.1:8000';
    } else {
      // Windows, macOS, Linux desktop
      return 'http://localhost:8000';
    }
  }

  /// POST JSON data to an endpoint. Returns decoded response body.
  /// Throws [ApiException] on failure.
  Future<Map<String, dynamic>> post(String endpoint, Map<String, dynamic> data) async {
    final url = Uri.parse('$baseUrl$endpoint');
    debugPrint('[ApiService] POST $url');
    try {
      final response = await http
          .post(
            url,
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode(data),
          )
          .timeout(const Duration(seconds: 30));

      debugPrint('[ApiService] Response ${response.statusCode}: ${response.body}');
      final body = jsonDecode(response.body) as Map<String, dynamic>;

      if (response.statusCode == 200 && body['status'] == 'success') {
        return body;
      } else {
        throw ApiException(
          body['message'] ?? 'Unknown server error',
          statusCode: response.statusCode,
        );
      }
    } on TimeoutException {
      debugPrint('[ApiService] Request timed out for $url');
      throw ApiException('Request timed out. Make sure the Django server is running on port 8000.');
    } on http.ClientException catch (e) {
      debugPrint('[ApiService] ClientException: $e');
      throw ApiException('Could not connect to server. Is the backend running on port 8000?');
    } on FormatException {
      throw ApiException('Received invalid response from server.');
    } catch (e) {
      if (e is ApiException) rethrow;
      debugPrint('[ApiService] Unexpected error: $e');
      throw ApiException('Network error: ${e.toString()}');
    }
  }

  // ── Convenience methods ──────────────────────────────────────────────

  Future<Map<String, dynamic>> registerPatient({
    required String firstName,
    required String lastName,
    required String username,
    required String password,
    required int age,
    required String bloodGroup,
    required String disease,
    required String doctorName,
    required String mobile,
    required String address,
  }) {
    return post('/patient/api/signup', {
      'first_name': firstName,
      'last_name': lastName,
      'username': username,
      'password': password,
      'age': age,
      'bloodgroup': bloodGroup,
      'disease': disease,
      'doctorname': doctorName,
      'mobile': mobile,
      'address': address,
    });
  }

  Future<Map<String, dynamic>> registerDonor({
    required String firstName,
    required String lastName,
    required String username,
    required String password,
    required String bloodGroup,
    required String mobile,
    required String address,
  }) {
    return post('/donor/api/signup', {
      'first_name': firstName,
      'last_name': lastName,
      'username': username,
      'password': password,
      'bloodgroup': bloodGroup,
      'mobile': mobile,
      'address': address,
    });
  }

  Future<Map<String, dynamic>> bookAppointment({
    required String mobile,
    required String date,
    required String time,
  }) {
    return post('/donor/api/book-appointment', {
      'mobile': mobile,
      'date': date,
      'time': time,
    });
  }
}

/// Custom exception for API errors.
class ApiException implements Exception {
  final String message;
  final int? statusCode;

  ApiException(this.message, {this.statusCode});

  @override
  String toString() => message;
}
