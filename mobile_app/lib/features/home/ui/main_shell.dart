import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../auth/providers/auth_provider.dart';
import '../../../core/ui/empty_view.dart';
import '../../../core/ui/loading_view.dart';
import '../../destination/providers/destination_provider.dart';
import '../../itinerary/providers/itinerary_provider.dart';
import '../../budget/providers/budget_provider.dart';
import '../../travel_plan/providers/travel_plan_provider.dart';
import '../../companion_matching/providers/companion_matching_provider.dart';
import '../../join_request/providers/join_request_provider.dart';
import '../../notification/providers/notification_provider.dart';
import '../../profile/providers/profile_provider.dart';

class MainShell extends StatefulWidget {
  const MainShell({super.key});

  @override
  State<MainShell> createState() => _MainShellState();
}

class _MainShellState extends State<MainShell> {
  int _index = 0;

  final _pages = const [
    _HomePage(),
    _ExplorePage(),
    _PlanPage(),
    _CompanionsPage(),
    _ProfilePage(),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: IndexedStack(index: _index, children: _pages),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (value) {
          setState(() => _index = value);
        },
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home_outlined), label: 'Home'),
          NavigationDestination(icon: Icon(Icons.explore_outlined), label: 'Explore'),
          NavigationDestination(icon: Icon(Icons.calendar_month_outlined), label: 'Plan'),
          NavigationDestination(icon: Icon(Icons.groups_outlined), label: 'Companions'),
          NavigationDestination(icon: Icon(Icons.person_outline), label: 'Profile'),
        ],
      ),
    );
  }
}

class _HomePage extends StatefulWidget {
  const _HomePage();

  @override
  State<_HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<_HomePage> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<DestinationProvider>().load();
      context.read<TravelPlanProvider>().load();
      context.read<NotificationProvider>().load();
    });
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final destinations = context.watch<DestinationProvider>();
    final plans = context.watch<TravelPlanProvider>();
    final name =
        auth.session?.user['full_name'] as String? ?? 'Traveler';

    return Scaffold(
      appBar: AppBar(title: Text('Namaste, $name')),
      body: destinations.isLoading || plans.isLoading
          ? const LoadingView()
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                TextField(
                  decoration: const InputDecoration(
                    labelText: 'Search trekking destinations',
                    prefixIcon: Icon(Icons.search),
                  ),
                  onSubmitted: (value) =>
                      destinations.load(search: value),
                ),
                const SizedBox(height: 16),
                const Text(
                  'Featured destinations',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 8),
                if (destinations.destinations.isEmpty)
                  const EmptyView(message: 'No destinations available.')
                else
                  ...destinations.destinations.take(6).map(
                        (destination) => Card(
                          child: ListTile(
                            leading: const Icon(Icons.terrain),
                            title: Text(destination['name']?.toString() ?? ''),
                            subtitle: Text(
                              destination['district_or_region']?.toString() ?? '',
                            ),
                            trailing: Text(
                              '${destination['estimated_duration'] ?? ''} days',
                            ),
                          ),
                        ),
                      ),
                const SizedBox(height: 16),
                const Text(
                  'Recently published plans',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
                ),
                if (plans.items.isEmpty)
                  const EmptyView(message: 'No published plans yet.')
                else
                  ...plans.items.take(5).map(
                        (plan) => Card(
                          child: ListTile(
                            title: Text(
                              'Trip budget: NPR ${plan['estimated_budget_per_person'] ?? 0}',
                            ),
                            subtitle: Text(
                              '${plan['start_date']} - ${plan['end_date']}',
                            ),
                          ),
                        ),
                      ),
              ],
            ),
    );
  }
}

class _ExplorePage extends StatefulWidget {
  const _ExplorePage();

  @override
  State<_ExplorePage> createState() => _ExplorePageState();
}

class _ExplorePageState extends State<_ExplorePage> {
  final _search = TextEditingController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<DestinationProvider>().load();
    });
  }

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<DestinationProvider>();
    return Scaffold(
      appBar: AppBar(title: const Text('Explore')),
      body: provider.isLoading
          ? const LoadingView()
          : provider.error != null
              ? _ReloadError(message: provider.error!)
              : ListView(
                  padding: const EdgeInsets.all(16),
                  children: [
                    TextField(
                      controller: _search,
                      decoration: InputDecoration(
                        labelText: 'Search destinations',
                        suffixIcon: IconButton(
                          icon: const Icon(Icons.search),
                          onPressed: () => provider.load(search: _search.text),
                        ),
                      ),
                    ),
                    const SizedBox(height: 12),
                    if (provider.destinations.isEmpty)
                      const EmptyView(message: 'No destinations found.')
                    else
                      ...provider.destinations.map(
                        (destination) => Card(
                          child: ListTile(
                            leading: const Icon(Icons.terrain),
                            title: Text(destination['name']?.toString() ?? ''),
                            subtitle: Text(
                              '${destination['district_or_region']} • '
                              '${destination['difficulty']}',
                            ),
                            trailing: Text(
                              'NPR ${destination['estimated_budget']}',
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
    );
  }
}

class _PlanPage extends StatefulWidget {
  const _PlanPage();

  @override
  State<_PlanPage> createState() => _PlanPageState();
}

class _PlanPageState extends State<_PlanPage> {
  final _people = TextEditingController(text: '1');
  final _transport = TextEditingController();
  final _food = TextEditingController();
  final _permits = TextEditingController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ItineraryProvider>().load();
      context.read<TravelPlanProvider>().load();
    });
  }

  @override
  void dispose() {
    _people.dispose();
    _transport.dispose();
    _food.dispose();
    _permits.dispose();
    super.dispose();
  }

  Future<void> _showCreateItinerary(BuildContext context) async {
    final destination = TextEditingController();
    final route = TextEditingController();
    final start = TextEditingController(text: '2026-12-31');
    final end = TextEditingController(text: '2027-01-05');
    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Create itinerary'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: destination,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Destination ID'),
              ),
              TextField(
                controller: route,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Route ID'),
              ),
              TextField(
                controller: start,
                decoration: const InputDecoration(labelText: 'Start YYYY-MM-DD'),
              ),
              TextField(
                controller: end,
                decoration: const InputDecoration(labelText: 'End YYYY-MM-DD'),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: const Text('Cancel'),
          ),
          TextButton(
            onPressed: () async {
              final destinationId = int.tryParse(destination.text);
              final routeId = int.tryParse(route.text);
              if (destinationId == null || routeId == null) return;
              final created =
                  await context.read<ItineraryProvider>().create({
                'destination': destinationId,
                'route': routeId,
                'start_date': start.text,
                'end_date': end.text,
              });
              if (created && dialogContext.mounted) {
                Navigator.pop(dialogContext);
              }
            },
            child: const Text('Create'),
          ),
        ],
      ),
    );
  }

  Future<void> _showCreateTravelPlan(BuildContext context) async {
    final itinerary = TextEditingController();
    final destination = TextEditingController();
    final start = TextEditingController(text: '2026-12-31');
    final end = TextEditingController(text: '2027-01-05');
    final budget = TextEditingController(text: '30000');
    final capacity = TextEditingController(text: '5');
    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Create travel plan'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: itinerary,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Itinerary ID'),
              ),
              TextField(
                controller: destination,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Destination ID'),
              ),
              TextField(
                controller: start,
                decoration: const InputDecoration(labelText: 'Start YYYY-MM-DD'),
              ),
              TextField(
                controller: end,
                decoration: const InputDecoration(labelText: 'End YYYY-MM-DD'),
              ),
              TextField(
                controller: budget,
                keyboardType: TextInputType.number,
                decoration:
                    const InputDecoration(labelText: 'Budget per person (NPR)'),
              ),
              TextField(
                controller: capacity,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Maximum participants'),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: const Text('Cancel'),
          ),
          TextButton(
            onPressed: () async {
              final created =
                  await context.read<TravelPlanProvider>().create({
                'itinerary': int.tryParse(itinerary.text),
                'destination': int.tryParse(destination.text),
                'start_date': start.text,
                'end_date': end.text,
                'estimated_budget_per_person':
                    int.tryParse(budget.text) ?? 0,
                'required_trekking_experience': 'beginner',
                'maximum_participants': int.tryParse(capacity.text) ?? 1,
                'description': '',
              });
              if (created && dialogContext.mounted) {
                Navigator.pop(dialogContext);
              }
            },
            child: const Text('Create'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final itineraries = context.watch<ItineraryProvider>();
    final budget = context.watch<BudgetProvider>();
    final plans = context.watch<TravelPlanProvider>();

    return Scaffold(
      appBar: AppBar(title: const Text('Plan')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'My itineraries',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
            Align(
              alignment: Alignment.centerRight,
              child: TextButton(
                onPressed: () => _showCreateItinerary(context),
                child: const Text('Create itinerary'),
              ),
            ),
          if (itineraries.isLoading)
            const LoadingView()
          else if (itineraries.items.isEmpty)
            const EmptyView(message: 'No itineraries yet.')
          else
            ...itineraries.items.map(
              (item) => Card(
                child: ListTile(
                  leading: const Icon(Icons.map_outlined),
                  title: Text('Itinerary ${item['id']}'),
                  subtitle: Text('${item['start_date']} - ${item['end_date']}'),
                ),
              ),
            ),
          const SizedBox(height: 16),
          const Text(
            'Budget calculator',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
          TextField(
            controller: _people,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Number of people'),
          ),
          const SizedBox(height: 8),
          TextField(
            controller: _transport,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Transportation (NPR)'),
          ),
          TextField(
            controller: _food,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Food (NPR)'),
          ),
          TextField(
            controller: _permits,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Permits (NPR)'),
          ),
          const SizedBox(height: 12),
          ElevatedButton(
            onPressed: () {
              int number = int.tryParse(_people.text) ?? 1;
              budget.calculate(
                people: number,
                expenses: {
                  'transportation': int.tryParse(_transport.text) ?? 0,
                  'food': int.tryParse(_food.text) ?? 0,
                  'permits': int.tryParse(_permits.text) ?? 0,
                },
              );
            },
            child: const Text('Calculate NPR budget'),
          ),
          if (budget.error != null)
            Text(budget.error!, style: const TextStyle(color: Colors.red))
          else if (budget.result != null)
            Card(
              child: ListTile(
                title: Text(
                  'Total: NPR ${budget.result!['total_estimated_cost']}',
                ),
                subtitle: Text(
                  'Per person: NPR ${budget.result!['estimated_cost_per_person']}',
                ),
              ),
            ),
          const SizedBox(height: 16),
          const Text(
            'Published plans',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
          Align(
            alignment: Alignment.centerRight,
            child: TextButton(
              onPressed: () => _showCreateTravelPlan(context),
              child: const Text('Create travel plan'),
            ),
          ),
          if (plans.error != null)
            Text(plans.error!)
          else
            ...plans.items.take(5).map(
              (plan) => Card(
                child: ListTile(
                  title: Text(
                    'NPR ${plan['estimated_budget_per_person']}/person',
                  ),
                  subtitle: Text('${plan['start_date']} - ${plan['end_date']}'),
                  trailing: const Icon(Icons.chevron_right),
                  onTap: () => showModalBottomSheet<void>(
                    context: context,
                    builder: (_) => Padding(
                      padding: const EdgeInsets.all(16),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.spaceAround,
                        children: [
                          TextButton(
                            onPressed: () => plans.action(
                              plan['id'] as int,
                              'publish',
                            ),
                            child: const Text('Publish'),
                          ),
                          TextButton(
                            onPressed: () => plans.action(
                              plan['id'] as int,
                              'close',
                            ),
                            child: const Text('Close'),
                          ),
                          TextButton(
                            onPressed: () => plans.action(
                              plan['id'] as int,
                              'cancel',
                            ),
                            child: const Text('Cancel'),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _CompanionsPage extends StatefulWidget {
  const _CompanionsPage();

  @override
  State<_CompanionsPage> createState() => _CompanionsPageState();
}

class _CompanionsPageState extends State<_CompanionsPage> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<CompanionMatchingProvider>().load();
      context.read<JoinRequestProvider>().load();
      context.read<JoinRequestProvider>().load(receivedOnly: true);
    });
  }

  @override
  Widget build(BuildContext context) {
    final matches = context.watch<CompanionMatchingProvider>();
    final joinRequests = context.watch<JoinRequestProvider>();
    return DefaultTabController(
      length: 3,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Companions'),
          bottom: const TabBar(
            tabs: [
              Tab(text: 'Matched plans'),
              Tab(text: 'Sent'),
              Tab(text: 'Received'),
            ],
          ),
        ),
        body: TabBarView(
          children: [
            matches.isLoading
                ? const LoadingView()
                : matches.error != null
                    ? _ReloadError(message: matches.error!)
                    : matches.matches.isEmpty
                        ? const EmptyView(message: 'No matching plans.')
                        : ListView(
                            children: matches.matches.map((match) {
                              final breakdown =
                                  match['breakdown'] as Map<String, dynamic>? ??
                                      {};
                              return Card(
                                margin: const EdgeInsets.all(12),
                                child: ListTile(
                                  title: Text(
                                    '${match['compatibility_percentage']}% compatible',
                                  ),
                                  subtitle: Text(
                                    breakdown.entries
                                        .map((entry) =>
                                            '${entry.key}: ${entry.value}')
                                        .join(' • '),
                                  ),
                                  trailing: TextButton(
                                    onPressed: () => joinRequests.send(
                                      match['travel_plan_id'] as int,
                                      'I would like to join this trip.',
                                    ),
                                    child: const Text('Request'),
                                  ),
                                ),
                              );
                            }).toList(),
                          ),
            joinRequests.isLoading
                ? const LoadingView()
                : joinRequests.sent.isEmpty
                    ? const EmptyView(message: 'No sent requests.')
                    : ListView(
                        children: joinRequests.sent.map(
                          (request) => Card(
                            child: ListTile(
                              title: Text('Request ${request['id']}'),
                              subtitle:
                                  Text(request['status']?.toString() ?? ''),
                              trailing: request['status'] == 'pending'
                                  ? TextButton(
                                      onPressed: () => joinRequests.action(
                                        request['id'] as int,
                                        'cancel',
                                      ),
                                      child: const Text('Cancel'),
                                    )
                                  : null,
                            ),
                          ),
                        ).toList(),
                      ),
            joinRequests.isLoading
                ? const LoadingView()
                : joinRequests.received.isEmpty
                    ? const EmptyView(message: 'No received requests.')
                    : ListView(
                        children: joinRequests.received.map(
                          (request) => Card(
                            child: ListTile(
                              title: Text('Request ${request['id']}'),
                              subtitle:
                                  Text(request['status']?.toString() ?? ''),
                              trailing: request['status'] == 'pending'
                                  ? Row(
                                      mainAxisSize: MainAxisSize.min,
                                      children: [
                                        TextButton(
                                          onPressed: () =>
                                              joinRequests.action(
                                            request['id'] as int,
                                            'accept',
                                          ),
                                          child: const Text('Accept'),
                                        ),
                                        TextButton(
                                          onPressed: () =>
                                              joinRequests.action(
                                            request['id'] as int,
                                            'reject',
                                          ),
                                          child: const Text('Reject'),
                                        ),
                                      ],
                                    )
                                  : null,
                            ),
                          ),
                        ).toList(),
                      ),
          ],
        ),
      ),
    );
  }
}

class _ReloadError extends StatelessWidget {
  final String message;

  const _ReloadError({required this.message});

  @override
  Widget build(BuildContext context) {
    return Center(child: Text(message));
  }
}

class _ProfilePage extends StatefulWidget {
  const _ProfilePage();

  @override
  State<_ProfilePage> createState() => _ProfilePageState();
}

class _ProfilePageState extends State<_ProfilePage> {
  final _name = TextEditingController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<NotificationProvider>().load();
      context.read<ProfileProvider>().load();
    });
  }

  @override
  void dispose() {
    _name.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final profile = context.watch<ProfileProvider>();
    final notifications = context.watch<NotificationProvider>();
    final name = (profile.user?['full_name'] ??
        auth.session?.user['full_name']) as String?;
    _name.text = name ?? '';

    return Scaffold(
      appBar: AppBar(title: const Text('Profile')),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              name ?? 'YatraMitra traveler',
              style: const TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 16),
            TextField(
              controller: _name,
              decoration: const InputDecoration(labelText: 'Full name'),
            ),
            const SizedBox(height: 12),
            ElevatedButton(
              onPressed: auth.isLoading
                  ? null
                  : () => auth.updateProfile({
                        'full_name': _name.text.trim(),
                        'profile': {
                          'home_location':
                              profile.user?['profile']?['home_location'] ??
                                  '',
                        },
                      }),
              child: const Text('Save profile'),
            ),
            const SizedBox(height: 24),
            const Text(
              'Notifications',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
            ),
            if (notifications.isLoading)
              const LoadingView()
            else if (notifications.items.isEmpty)
              const EmptyView(message: 'No notifications.')
            else
              ...notifications.items.take(10).map(
                    (item) => Card(
                      child: ListTile(
                        leading: Icon(
                          item['is_read'] == true
                              ? Icons.notifications_none
                              : Icons.notifications_active,
                        ),
                        title: Text(item['title']?.toString() ?? ''),
                        subtitle: Text(item['message']?.toString() ?? ''),
                        trailing: item['is_read'] == true
                            ? null
                            : TextButton(
                                onPressed: () => notifications.markRead(
                                  item['id'] as int,
                                ),
                                child: const Text('Read'),
                              ),
                      ),
                    ),
                  ),
            TextButton(
              onPressed: notifications.markAllRead,
              child: const Text('Mark all as read'),
            ),
            const SizedBox(height: 12),
            ElevatedButton(
              onPressed: () => context.read<AuthProvider>().logout(),
              child: const Text('Sign out'),
            ),
          ],
        ),
      ),
    );
  }
}
