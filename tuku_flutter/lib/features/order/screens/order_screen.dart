import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:geolocator/geolocator.dart';
import 'package:http/http.dart' as http;
import 'package:latlong2/latlong.dart';

class _Location {
  const _Location(this.name, this.lat, this.lng);
  final String name;
  final double lat;
  final double lng;
  LatLng get latLng => LatLng(lat, lng);
}

const List<_Location> _kLocations = [
  _Location('Paminano Primary School', 2.8120, 32.2610),
  _Location('Full Gospel Church', 2.7980, 32.2520),
  _Location('St John Paul II College Gulu', 2.8180, 32.2890),
  _Location('Gulu Airport', 2.8020, 32.2720),
  _Location('Saesoon Church', 2.7870, 32.2690),
  _Location('O3 Lounge, Arena & Sports Bar', 2.7840, 32.2750),
  _Location('Laliya Market', 2.8210, 32.2980),
  _Location('Kabedopong Market', 2.8080, 32.2990),
  _Location('Sir Samuel Baker Secondary School', 2.8230, 32.3300),
  _Location('Ocer Campion Jesuit College Gulu', 2.8060, 32.3390),
  _Location('Gulu Community Park (World Embrace)', 2.8170, 32.3340),
  _Location('The Lookout Café', 2.7930, 32.3070),
  _Location('Hotel Judith Gulu', 2.7940, 32.3160),
  _Location('Gulu University (GU)', 2.7880, 32.3100),
  _Location('Jaca Gardens', 2.7850, 32.3190),
  _Location('The BIG FIX Guesthouse', 2.7800, 32.3370),
  _Location('Pageya Trading Centre / Big Fix Dog Hospital', 2.7730, 32.3400),
  _Location('Forest Hill Manor Gulu', 2.7900, 32.2980),
  _Location('Gulu Regional Referral Hospital', 2.7800, 32.2980),
  _Location('Bjz', 2.7810, 32.3050),
  _Location('Cynibel Supermarket', 2.7770, 32.3040),
  _Location('Bishop Angelo Negri College', 2.7700, 32.2760),
  _Location('THE RECREATION PROJECT GULU', 2.7680, 32.2880),
  _Location('Lightray Roestbar', 2.7700, 32.2640),
  _Location('St. Mary\'s Lacor Hospital', 2.7650, 32.2530),
  _Location('Buganda Pub', 2.7730, 32.3000),
  _Location('Ace Spa Gulu', 2.7740, 32.3150),
  _Location('O\'YETE Coffee Gulu', 2.7590, 32.3030),
  _Location('Freedom Drillers Limited', 2.7490, 32.2800),
  _Location('Zhongmei Engineering', 2.7400, 32.2890),
  _Location('Judith Junior City School', 2.7540, 32.3170),
  _Location('Mackmot Traders (U) Limited', 2.7450, 32.3280),
];

const _kGuluCenter = LatLng(2.7809, 32.2990);

class OrderScreen extends StatefulWidget {
  const OrderScreen({super.key});

  @override
  State<OrderScreen> createState() => _OrderScreenState();
}

class _OrderScreenState extends State<OrderScreen> {
  final _mapController = MapController();
  final _destinationController = TextEditingController();
  final _destinationFocus = FocusNode();

  LatLng? _currentPosition;
  _Location? _selectedDestination;
  bool _locating = true;
  String? _locationError;
  bool _showSuggestions = false;

  List<LatLng> _routePoints = [];
  double? _routeDistanceMeters;
  bool _fetchingRoute = false;

  @override
  void initState() {
    super.initState();
    _destinationFocus.addListener(() {
      setState(() => _showSuggestions = _destinationFocus.hasFocus);
    });
    _fetchLocation();
  }

  @override
  void dispose() {
    _destinationController.dispose();
    _destinationFocus.dispose();
    super.dispose();
  }

  Future<void> _fetchLocation() async {
    try {
      var permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) {
        permission = await Geolocator.requestPermission();
      }
      if (permission == LocationPermission.denied ||
          permission == LocationPermission.deniedForever) {
        if (mounted) {
          setState(() {
            _locationError = 'Location permission denied.';
            _locating = false;
          });
        }
        return;
      }

      final pos = await Geolocator.getCurrentPosition(
        locationSettings: const LocationSettings(accuracy: LocationAccuracy.high),
      );
      if (!mounted) return;

      final latLng = LatLng(pos.latitude, pos.longitude);
      setState(() {
        _currentPosition = latLng;
        _locating = false;
      });
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) _mapController.move(latLng, 15);
      });
    } catch (_) {
      if (mounted) {
        setState(() {
          _locationError = 'Could not get your location.';
          _locating = false;
        });
      }
    }
  }

  void _selectDestination(_Location loc) {
    setState(() {
      _selectedDestination = loc;
      _destinationController.text = loc.name;
      _showSuggestions = false;
      _routePoints = [];
      _routeDistanceMeters = null;
    });
    _destinationFocus.unfocus();
    _fetchRoute();
  }

  Future<void> _fetchRoute() async {
    if (_currentPosition == null || _selectedDestination == null) return;

    final from = _currentPosition!;
    final to = _selectedDestination!.latLng;

    setState(() => _fetchingRoute = true);

    try {
      final uri = Uri.parse(
        'https://router.project-osrm.org/route/v1/driving'
        '/${from.longitude},${from.latitude}'
        ';${to.longitude},${to.latitude}'
        '?overview=full&geometries=geojson',
      );

      final response = await http.get(uri).timeout(const Duration(seconds: 10));
      final body = jsonDecode(response.body) as Map<String, dynamic>;
      final routes = body['routes'] as List;
      if (routes.isEmpty) throw Exception('no route');

      final route = routes.first as Map<String, dynamic>;
      final meters = (route['distance'] as num).toDouble();
      final coords = (route['geometry']['coordinates'] as List)
          .map((c) => LatLng((c[1] as num).toDouble(), (c[0] as num).toDouble()))
          .toList();

      if (!mounted) return;
      setState(() {
        _routePoints = coords;
        _routeDistanceMeters = meters;
        _fetchingRoute = false;
      });
    } catch (_) {
      // Fallback: straight-line distance
      const dist = Distance();
      final meters = dist.as(LengthUnit.Meter, from, to);
      if (!mounted) return;
      setState(() {
        _routePoints = [from, to];
        _routeDistanceMeters = meters;
        _fetchingRoute = false;
      });
    }

    // Fit map to show both markers above the bottom panel
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      _mapController.fitCamera(
        CameraFit.bounds(
          bounds: LatLngBounds.fromPoints([from, to]),
          padding: const EdgeInsets.fromLTRB(48, 80, 48, 320),
        ),
      );
    });
  }

  String _formatDistance(double meters) {
    if (meters < 1000) return '${meters.round()} m';
    return '${(meters / 1000).toStringAsFixed(1)} km';
  }

  List<_Location> get _suggestions {
    final query = _destinationController.text.trim().toLowerCase();
    if (query.isEmpty) return _kLocations.take(6).toList();
    return _kLocations.where((l) => l.name.toLowerCase().contains(query)).toList();
  }

  String get _fromLabel {
    if (_locating) return 'Getting your location…';
    if (_locationError != null) return _locationError!;
    final p = _currentPosition!;
    return '${p.latitude.toStringAsFixed(4)}° N, ${p.longitude.toStringAsFixed(4)}° E';
  }

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    final keyboardHeight = MediaQuery.of(context).viewInsets.bottom;

    return Scaffold(
      resizeToAvoidBottomInset: false,
      extendBodyBehindAppBar: true,
      appBar: AppBar(
        backgroundColor: Colors.transparent,
        elevation: 0,
        foregroundColor: Colors.black87,
      ),
      body: Stack(
        children: [
          FlutterMap(
            mapController: _mapController,
            options: const MapOptions(
              initialCenter: _kGuluCenter,
              initialZoom: 14,
            ),
            children: [
              TileLayer(
                urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                userAgentPackageName: 'com.tukurides.app',
              ),
              if (_routePoints.isNotEmpty)
                PolylineLayer(
                  polylines: [
                    Polyline(
                      points: _routePoints,
                      strokeWidth: 5,
                      color: colorScheme.primary,
                    ),
                  ],
                ),
              MarkerLayer(
                markers: [
                  if (_currentPosition != null)
                    Marker(
                      point: _currentPosition!,
                      width: 44,
                      height: 44,
                      child: Container(
                        decoration: BoxDecoration(
                          color: colorScheme.primary,
                          shape: BoxShape.circle,
                          border: Border.all(color: Colors.white, width: 3),
                          boxShadow: [
                            BoxShadow(
                              color: colorScheme.primary.withValues(alpha: 0.4),
                              blurRadius: 8,
                              spreadRadius: 2,
                            ),
                          ],
                        ),
                        child: const Icon(Icons.person, color: Colors.white, size: 22),
                      ),
                    ),
                  if (_selectedDestination != null)
                    Marker(
                      point: _selectedDestination!.latLng,
                      width: 40,
                      height: 48,
                      child: const Icon(Icons.location_pin, color: Colors.red, size: 48),
                    ),
                ],
              ),
            ],
          ),

          Positioned(
            left: 0,
            right: 0,
            bottom: keyboardHeight,
            child: _BottomPanel(
              fromLabel: _fromLabel,
              destinationController: _destinationController,
              destinationFocus: _destinationFocus,
              showSuggestions: _showSuggestions,
              suggestions: _suggestions,
              onSuggestionTap: _selectDestination,
              canBook: _currentPosition != null && _selectedDestination != null && !_fetchingRoute,
              onChanged: () => setState(() {}),
              fetchingRoute: _fetchingRoute,
              distanceLabel: _routeDistanceMeters != null
                  ? _formatDistance(_routeDistanceMeters!)
                  : null,
            ),
          ),
        ],
      ),
    );
  }
}

class _BottomPanel extends StatelessWidget {
  const _BottomPanel({
    required this.fromLabel,
    required this.destinationController,
    required this.destinationFocus,
    required this.showSuggestions,
    required this.suggestions,
    required this.onSuggestionTap,
    required this.canBook,
    required this.onChanged,
    required this.fetchingRoute,
    required this.distanceLabel,
  });

  final String fromLabel;
  final TextEditingController destinationController;
  final FocusNode destinationFocus;
  final bool showSuggestions;
  final List<_Location> suggestions;
  final void Function(_Location) onSuggestionTap;
  final bool canBook;
  final VoidCallback onChanged;
  final bool fetchingRoute;
  final String? distanceLabel;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final colorScheme = theme.colorScheme;

    return Container(
      decoration: BoxDecoration(
        color: colorScheme.surface,
        borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.12),
            blurRadius: 20,
            offset: const Offset(0, -4),
          ),
        ],
      ),
      child: SafeArea(
        top: false,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const SizedBox(height: 12),
            Container(
              width: 40,
              height: 4,
              decoration: BoxDecoration(
                color: colorScheme.onSurface.withValues(alpha: 0.2),
                borderRadius: BorderRadius.circular(2),
              ),
            ),
            const SizedBox(height: 20),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // From
                  TextField(
                    readOnly: true,
                    controller: TextEditingController(text: fromLabel),
                    decoration: InputDecoration(
                      labelText: 'From',
                      prefixIcon: Icon(Icons.my_location, color: colorScheme.primary),
                      filled: true,
                      fillColor: colorScheme.surfaceContainerHighest.withValues(alpha: 0.4),
                    ),
                  ),
                  const SizedBox(height: 12),

                  // To
                  TextField(
                    controller: destinationController,
                    focusNode: destinationFocus,
                    decoration: const InputDecoration(
                      labelText: 'To',
                      hintText: 'Where are you going?',
                      prefixIcon: Icon(Icons.location_on_outlined),
                    ),
                    onChanged: (_) => onChanged(),
                  ),

                  // Route loading indicator
                  if (fetchingRoute)
                    const Padding(
                      padding: EdgeInsets.only(top: 8),
                      child: LinearProgressIndicator(),
                    ),

                  // Distance chip
                  if (distanceLabel != null && !fetchingRoute)
                    Padding(
                      padding: const EdgeInsets.only(top: 8),
                      child: Row(
                        children: [
                          Icon(Icons.straighten, size: 15, color: colorScheme.primary),
                          const SizedBox(width: 6),
                          Text(
                            distanceLabel!,
                            style: theme.textTheme.bodySmall?.copyWith(
                              color: colorScheme.primary,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ],
                      ),
                    ),

                  // Suggestions
                  if (showSuggestions && suggestions.isNotEmpty) ...[
                    const SizedBox(height: 6),
                    Container(
                      constraints: const BoxConstraints(maxHeight: 220),
                      decoration: BoxDecoration(
                        color: colorScheme.surface,
                        border: Border.all(color: colorScheme.outlineVariant),
                        borderRadius: BorderRadius.circular(12),
                        boxShadow: [
                          BoxShadow(
                            color: Colors.black.withValues(alpha: 0.06),
                            blurRadius: 8,
                          ),
                        ],
                      ),
                      child: ListView.separated(
                        shrinkWrap: true,
                        padding: const EdgeInsets.symmetric(vertical: 4),
                        itemCount: suggestions.length,
                        separatorBuilder: (_, _) => const Divider(height: 1, indent: 48),
                        itemBuilder: (context, i) {
                          final loc = suggestions[i];
                          return ListTile(
                            leading: const Icon(Icons.place_outlined),
                            title: Text(loc.name, style: Theme.of(context).textTheme.bodyMedium),
                            dense: true,
                            onTap: () => onSuggestionTap(loc),
                          );
                        },
                      ),
                    ),
                  ],

                  const SizedBox(height: 20),

                  FilledButton(
                    onPressed: canBook ? () {} : null,
                    style: FilledButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 16),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                    ),
                    child: const Text('Book Tuku', style: TextStyle(fontSize: 16)),
                  ),
                  const SizedBox(height: 8),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
