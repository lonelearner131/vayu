import 'package:flutter/foundation.dart';
import 'package:firebase_database/firebase_database.dart';
import '../models/threat.dart';

class DatabaseService extends ChangeNotifier {
  final FirebaseDatabase _db = FirebaseDatabase.instance;
  
  List<Threat> _allThreats = [];
  List<Map<dynamic, dynamic>> _activeRoutes = [];
  
  // --- SETTINGS STATE ---
  bool showCritical = true;
  bool showHigh = true;
  bool showMedium = false; // Hide minor traffic by default
  bool showLow = false;
  
  bool liveTrafficEnabled = false;
  bool satelliteView = false;

  DatabaseService() {
    _listenToThreats();
    _listenToRoutes();
  }

  // A getter that automatically filters the threats based on our toggles
  List<Threat> get activeThreats {
    return _allThreats.where((threat) {
      if (threat.severity == 'Critical' && showCritical) return true;
      if (threat.severity == 'High' && showHigh) return true;
      if (threat.severity == 'Medium' && showMedium) return true;
      if ((threat.severity == 'Low' || threat.severity == 'Unknown') && showLow) return true;
      return false;
    }).toList();
  }

  List<Map<dynamic, dynamic>> get activeRoutes => _activeRoutes;

  // --- SETTINGS TOGGLE FUNCTIONS ---
  void toggleSeverity(String level, bool value) {
    if (level == 'Critical') showCritical = value;
    if (level == 'High') showHigh = value;
    if (level == 'Medium') showMedium = value;
    if (level == 'Low') showLow = value;
    notifyListeners();
  }

  void toggleMapLayer(String layer, bool value) {
    if (layer == 'Traffic') liveTrafficEnabled = value;
    if (layer == 'Satellite') satelliteView = value;
    notifyListeners();
  }

  void _listenToThreats() {
    _db.ref('/active_threats').onValue.listen((event) {
      final data = event.snapshot.value as Map<dynamic, dynamic>?;
      if (data != null) {
        final List<Threat> threats = [];
        data.forEach((key, value) {
          if (value is Map) {
            threats.add(Threat.fromJson(key.toString(), value));
          }
        });
        _allThreats = threats;
        notifyListeners();
      } else {
        _allThreats = [];
        notifyListeners();
      }
    });
  }

  void _listenToRoutes() {
    _db.ref('/active_routes').onValue.listen((event) {
      final data = event.snapshot.value as Map<dynamic, dynamic>?;
      if (data != null) {
        final List<Map<dynamic, dynamic>> routes = [];
        data.forEach((key, value) {
          if (value is Map) {
            routes.add(value);
          }
        });
        _activeRoutes = routes;
        notifyListeners();
      } else {
        _activeRoutes = [];
        notifyListeners();
      }
    });
  }
}