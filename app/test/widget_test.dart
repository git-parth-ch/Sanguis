import 'package:flutter_test/flutter_test.dart';
import 'package:app/main.dart';

void main() {
  testWidgets('App smoke test — home screen renders', (WidgetTester tester) async {
    await tester.pumpWidget(const SanguisApp());

    // Verify the home screen renders with the app title
    expect(find.text('Sanguis'), findsOneWidget);
    expect(find.text('Patient Registration'), findsOneWidget);
    expect(find.text('Donor Registration'), findsOneWidget);
    expect(find.text('Book Appointment'), findsOneWidget);
  });
}
