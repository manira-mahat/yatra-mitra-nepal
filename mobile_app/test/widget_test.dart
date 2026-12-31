import 'package:flutter_test/flutter_test.dart';

import 'package:yatramitra_nepal/app/app.dart';
import 'package:yatramitra_nepal/features/auth/providers/auth_provider.dart';
import 'package:yatramitra_nepal/services/api_service.dart';
import 'package:yatramitra_nepal/services/storage_service.dart';

void main() {
  testWidgets('application renders onboarding theme foundation',
      (WidgetTester tester) async {
    final storage = StorageService();
    final api = ApiService(storage: storage);
    final auth = AuthProvider(storage: storage, api: api);

    await tester.pumpWidget(YatraMitraApp(authProvider: auth));
    await tester.pump();

    expect(find.text('YatraMitra Nepal'), findsWidgets);
  });
}
