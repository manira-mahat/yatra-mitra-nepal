class PaginatedResponse<T> {
  final List<T> items;
  final int? count;
  final String? next;
  final String? previous;

  const PaginatedResponse({
    required this.items,
    this.count,
    this.next,
    this.previous,
  });

  factory PaginatedResponse.fromJson(
    dynamic json,
    T Function(Map<String, dynamic>) itemMapper,
  ) {
    if (json is List) {
      return PaginatedResponse(items: json.cast<Map<String, dynamic>>().map(itemMapper).toList());
    }
    if (json is Map<String, dynamic>) {
      final raw = json['results'];
      final items = raw is List
          ? raw.cast<Map<String, dynamic>>().map(itemMapper).toList()
          : <T>[];
      return PaginatedResponse(
        items: items,
        count: json['count'] as int?,
        next: json['next'] as String?,
        previous: json['previous'] as String?,
      );
    }
    return const PaginatedResponse(items: []);
  }
}
