import 'package:flutter/widgets.dart';
import 'package:provider/provider.dart';

import '../features/auth/providers/auth_provider.dart';
import '../features/budget/providers/budget_provider.dart';
import '../features/companion_matching/providers/companion_matching_provider.dart';
import '../features/destination/providers/destination_provider.dart';
import '../features/itinerary/providers/itinerary_provider.dart';
import '../features/notification/providers/notification_provider.dart';
import '../features/profile/providers/profile_provider.dart';
import '../features/join_request/providers/join_request_provider.dart';
import '../features/review/providers/review_provider.dart';
import '../features/travel_plan/providers/travel_plan_provider.dart';
import '../services/api_service.dart';
import '../services/storage_service.dart';
import 'app.dart';

Future<Widget> createApplication() async {
  final storage = StorageService();
  final api = ApiService(storage: storage);
  final auth = AuthProvider(storage: storage, api: api);

  await auth.bootstrap();

  return MultiProvider(
    providers: [
      ChangeNotifierProvider<AuthProvider>.value(value: auth),
      ChangeNotifierProvider(create: (_) => DestinationProvider(api)),
      ChangeNotifierProvider(create: (_) => ItineraryProvider(api)),
      ChangeNotifierProvider(create: (_) => BudgetProvider(api)),
      ChangeNotifierProvider(create: (_) => TravelPlanProvider(api)),
      ChangeNotifierProvider(create: (_) => CompanionMatchingProvider(api)),
      ChangeNotifierProvider(create: (_) => NotificationProvider(api)),
      ChangeNotifierProvider(create: (_) => ProfileProvider(api)),
      ChangeNotifierProvider(create: (_) => JoinRequestProvider(api)),
      ChangeNotifierProvider(create: (_) => ReviewProvider(api)),
    ],
    child: YatraMitraApp(authProvider: auth),
  );
}
