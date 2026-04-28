import 'package:flutter/material.dart';
import 'package:google_maps_flutter/google_maps_flutter.dart';
import 'package:provider/provider.dart';
import '../services/database_service.dart';
import '../widgets/alert_sidebar.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  GoogleMapController? _mapController;

  static const CameraPosition _initialIndiaPosition = CameraPosition(
    target: LatLng(20.5937, 78.9629),
    zoom: 5.0,
  );

  // Minimal dark mode style for Google Maps
  final String _darkMapStyle = '''
  [
    {"elementType": "geometry","stylers": [{"color": "#212121"}]},
    {"elementType": "labels.icon","stylers": [{"visibility": "off"}]},
    {"elementType": "labels.text.fill","stylers": [{"color": "#757575"}]},
    {"elementType": "labels.text.stroke","stylers": [{"color": "#212121"}]},
    {"featureType": "administrative","elementType": "geometry","stylers": [{"color": "#757575"}]},
    {"featureType": "administrative.country","elementType": "labels.text.fill","stylers": [{"color": "#9e9e9e"}]},
    {"featureType": "poi","elementType": "labels.text.fill","stylers": [{"color": "#757575"}]},
    {"featureType": "road","elementType": "geometry.fill","stylers": [{"color": "#2c2c2c"}]},
    {"featureType": "road.highway","elementType": "geometry","stylers": [{"color": "#3c3c3c"}]},
    {"featureType": "water","elementType": "geometry","stylers": [{"color": "#000000"}]}
  ]
  ''';

  @override
  Widget build(BuildContext context) {
    // Listen to the database service for state changes and filters
    final db = context.watch<DatabaseService>();
    final threats = db.activeThreats;

    // Create map circles from filtered threats
    final Set<Circle> threatCircles = threats.map((threat) {
      Color circleColor;
      switch (threat.severity) {
        case 'Critical': circleColor = Colors.red; break;
        case 'High': circleColor = Colors.orange; break;
        case 'Medium': circleColor = Colors.yellow; break;
        default: circleColor = Colors.cyan; break;
      }
      return Circle(
        circleId: CircleId(threat.id),
        center: LatLng(threat.latitude, threat.longitude),
        radius: 50000, // 50km radius for visibility
        fillColor: circleColor.withOpacity(0.3),
        strokeColor: circleColor,
        strokeWidth: 2,
      );
    }).toSet();

    // 🗺️ Decode the route points from Firebase into a neon Polyline
    final Set<Polyline> activePolylines = db.activeRoutes.map((route) {
      final List<dynamic> rawPoints = route['points'] ?? [];
      
      // Safety check to ensure numbers are always doubles to prevent Flutter crashes
      final List<LatLng> points = rawPoints.map((p) {
        final lat = (p['lat'] as num?)?.toDouble() ?? 0.0;
        final lng = (p['lng'] as num?)?.toDouble() ?? 0.0;
        return LatLng(lat, lng);
      }).toList();

      return Polyline(
        polylineId: PolylineId(route['id']?.toString() ?? 'default_route'),
        color: Colors.blueAccent, // Bright neon blue for the active route
        width: 5,
        points: points,
        jointType: JointType.round,
        patterns: [PatternItem.dash(20), PatternItem.gap(10)], // Makes it a cool dashed line!
      );
    }).toSet();

    return Scaffold(
      appBar: AppBar(
        title: const Text(
          'VAYU DYNAMIC ROUTING & RISK OPERATIONS',
          style: TextStyle(fontWeight: FontWeight.bold, letterSpacing: 1.5, fontSize: 16),
        ),
        actions: [
          // 🔥 THE SETTINGS BUTTON NOW CALLS THE MODAL WITH JUST THE CONTEXT
          IconButton(
            icon: const Icon(Icons.settings, color: Color(0xFF00FFCC)),
            onPressed: () => _showSettingsModal(context),
          ),
          const SizedBox(width: 16),
        ],
      ),
      body: Row(
        children: [
          // Left Sidebar for Alerts
          const AlertSidebar(),
          
          // Main Body: Google Map
          Expanded(
            child: GoogleMap(
              initialCameraPosition: _initialIndiaPosition,
              onMapCreated: (controller) {
                _mapController = controller;
                _mapController?.setMapStyle(_darkMapStyle);
              },
              circles: threatCircles,
              polylines: activePolylines, // 🔥 BOOM. ROUTE ENGINE ADDED.
              // 🔥 MAP LAYERS ARE NOW DYNAMIC BASED ON SETTINGS
              mapType: db.satelliteView ? MapType.satellite : MapType.normal,
              trafficEnabled: db.liveTrafficEnabled,
              myLocationEnabled: false,
              zoomControlsEnabled: true,
              mapToolbarEnabled: false,
              compassEnabled: false,
            ),
          ),
        ],
      ),
    );
  }

  // 🔥 THE LAG-FREE SETTINGS MODAL
  void _showSettingsModal(BuildContext context) {
    showModalBottomSheet(
      context: context,
      backgroundColor: const Color(0xFF1E2128),
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (context) {
        // 🔥 The Consumer widget completely removes the UI delay
        return Consumer<DatabaseService>(
          builder: (context, db, child) {
            return Padding(
              padding: const EdgeInsets.all(24.0),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('MAP CONTROLS', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.white, letterSpacing: 1.2)),
                  const SizedBox(height: 16),
                  SwitchListTile(
                    title: const Text('Live Traffic Layer', style: TextStyle(color: Colors.white)),
                    activeColor: const Color(0xFF00FFCC),
                    value: db.liveTrafficEnabled,
                    onChanged: (val) => db.toggleMapLayer('Traffic', val),
                  ),
                  SwitchListTile(
                    title: const Text('Satellite Imagery', style: TextStyle(color: Colors.white)),
                    activeColor: const Color(0xFF00FFCC),
                    value: db.satelliteView,
                    onChanged: (val) => db.toggleMapLayer('Satellite', val),
                  ),
                  const Divider(color: Color(0xFF262A33), height: 32),
                  const Text('THREAT FILTERS', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.white, letterSpacing: 1.2)),
                  const SizedBox(height: 16),
                  CheckboxListTile(
                    title: const Text('Critical Threats', style: TextStyle(color: Colors.redAccent)),
                    activeColor: Colors.redAccent,
                    value: db.showCritical,
                    onChanged: (val) => db.toggleSeverity('Critical', val ?? true),
                  ),
                  CheckboxListTile(
                    title: const Text('High Threats', style: TextStyle(color: Colors.orangeAccent)),
                    activeColor: Colors.orangeAccent,
                    value: db.showHigh,
                    onChanged: (val) => db.toggleSeverity('High', val ?? true),
                  ),
                  CheckboxListTile(
                    title: const Text('Medium/Low Threats', style: TextStyle(color: Colors.white70)),
                    activeColor: const Color(0xFF00FFCC),
                    value: db.showMedium,
                    onChanged: (val) {
                      db.toggleSeverity('Medium', val ?? false);
                      db.toggleSeverity('Low', val ?? false);
                    },
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }
}