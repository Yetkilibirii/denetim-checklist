# Demystify SwiftUI Performance - WWDC23

> Summary of key concepts from Apple's WWDC23 session on SwiftUI performance.

## Session Overview

This session covers three main areas:
1. **Dependencies** - How SwiftUI tracks what needs to update
2. **Identity** - How SwiftUI identifies views across updates
3. **Body** - How view bodies are evaluated and optimized

## Dependencies

### How SwiftUI Tracks Dependencies
- SwiftUI automatically tracks which properties a view reads
- Only properties actually accessed in `body` create dependencies
- Changes to tracked properties trigger view updates

### Types of Dependencies
1. **@State** - Local view state
2. **@Binding** - Two-way connection to external state
3. **@Environment** - Values from the environment
4. **@Observable** - Observable models (iOS 17+)

### Minimizing Update Scope
```swift
// Bad: Entire view updates when any property changes
struct ContentView: View {
    @State var counter = 0
    @State var name = ""

    var body: some View {
        VStack {
            Text("\(counter)")
            Text(name)
        }
    }
}

// Good: Split into focused views
struct CounterView: View {
    @State var counter = 0
    var body: some View { Text("\(counter)") }
}

struct NameView: View {
    @State var name = ""
    var body: some View { Text(name) }
}
```

## Identity

### Structural Identity
- Determined by position in view hierarchy
- Branches in control flow create distinct identities

```swift
// These are different views based on condition
if showDetails {
    DetailView() // Identity A
} else {
    SummaryView() // Identity B
}
```

### Explicit Identity
- Set with `.id()` modifier or `Identifiable` conformance
- Critical for `ForEach` and lists

### Identity Stability
**Stable identity** = Same identifier for same logical item

```swift
// Unstable: New ID every render
ForEach(items, id: \.description) { item in
    Row(item) // Recreated if description changes
}

// Stable: Consistent ID
ForEach(items, id: \.persistentID) { item in
    Row(item) // Preserved across updates
}
```

### Identity Impact on Performance
- Changing identity = View destruction + recreation
- Preservation = Incremental update
- Animations tied to identity

## Body Evaluation

### When Body is Called
1. View is first created
2. Dependency changes
3. Identity changes

### Making Body Faster

#### Avoid Allocations
```swift
// Bad: Allocates every call
var body: some View {
    let formatter = DateFormatter()
    Text(formatter.string(from: date))
}

// Good: Reuse formatter
static let formatter = DateFormatter()

var body: some View {
    Text(Self.formatter.string(from: date))
}
```

#### Avoid Computation
```swift
// Bad: Sorts every body call
var body: some View {
    List(items.sorted()) { Row($0) }
}

// Good: Sort once
let sortedItems: [Item]

var body: some View {
    List(sortedItems) { Row($0) }
}
```

#### Avoid Heavy Views
```swift
// Consider lazy containers for long lists
LazyVStack {
    ForEach(items) { item in
        ExpensiveRow(item)
    }
}
```

## Key Takeaways

### 1. Narrow Your Dependencies
- Only include state that the view actually uses
- Split views to isolate dependencies
- Push state to leaf views when possible

### 2. Stabilize Identity
- Use persistent, unique identifiers
- Avoid computed or volatile IDs
- Understand structural vs explicit identity

### 3. Optimize Body
- Move work outside of body
- Cache expensive computations
- Use lazy containers for large collections

## Debugging Tips from Session

### Instruments SwiftUI Template
- View Body lane shows evaluations
- Hover for evaluation count
- Color indicates relative cost

### Print Debugging
```swift
var body: some View {
    let _ = print("Body evaluated: \(Self.self)")
    // ...
}
```

### Self._printChanges()
```swift
var body: some View {
    let _ = Self._printChanges() // Debug only!
    // ...
}
```

## Code Patterns to Avoid

| Pattern | Problem | Solution |
|---------|---------|----------|
| `UUID()` in `id:` | New ID each render | Use persistent ID |
| Formatter in body | Allocation cost | Static or cached formatter |
| `.sorted()` in body | Sorts every render | Pre-sort data |
| Large `@Observable` | Broad invalidation | Split into focused models |
| Deep nesting | Layout cost | Flatten or use containers |

## Related Sessions

- Discover Observation in SwiftUI (WWDC23)
- What's new in SwiftUI (WWDC23)
- SwiftUI Essentials (WWDC19)

## Resources

- [Session Video](https://developer.apple.com/videos/play/wwdc2023/10160/)
- [Sample Code](https://developer.apple.com/documentation/swiftui)
