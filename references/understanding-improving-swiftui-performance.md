# Understanding and Improving SwiftUI Performance

## How SwiftUI Rendering Works

### The Update Cycle
1. **State Change**: A `@State`, `@Observable`, or other source of truth changes
2. **Dependency Tracking**: SwiftUI identifies views dependent on changed state
3. **Body Evaluation**: Affected view bodies are re-evaluated
4. **Diffing**: SwiftUI compares old and new view descriptions
5. **Rendering**: Only actual changes are applied to the render tree

### View Identity
SwiftUI uses two types of identity:

**Structural Identity**
- Position in the view hierarchy
- Determined by control flow (`if`, `switch`, `ForEach`)

**Explicit Identity**
- Provided via `id()` modifier or `Identifiable` conformance
- Critical for lists and collections

## Performance Fundamentals

### Minimize Body Evaluations
```swift
// Bad: Parent updates cause child updates
struct ParentView: View {
    @State var count = 0
    @State var name = ""

    var body: some View {
        VStack {
            Text("Count: \(count)")
            ChildView(name: name) // Updates when count changes!
        }
    }
}

// Better: Isolate state
struct ParentView: View {
    var body: some View {
        VStack {
            CounterView()
            NameView()
        }
    }
}
```

### Stable Identity for Collections
```swift
// Bad: Unstable identity
ForEach(items, id: \.self) { item in
    Row(item)
}

// Good: Stable identity
struct Item: Identifiable {
    let id: UUID
    var name: String
}

ForEach(items) { item in
    Row(item)
}
```

### Avoid Work in Body
```swift
// Bad: Sorting every body evaluation
var body: some View {
    List(items.sorted()) { item in
        Row(item)
    }
}

// Good: Sort when data changes
@State private var sortedItems: [Item] = []

var body: some View {
    List(sortedItems) { item in
        Row(item)
    }
    .onChange(of: items) { _, newItems in
        sortedItems = newItems.sorted()
    }
}
```

## State Management Patterns

### Push State Down
Move state to the lowest possible level in the hierarchy.

```swift
// Instead of one big model
@Observable class AppModel {
    var user: User
    var settings: Settings
    var items: [Item]
}

// Use focused models
@Observable class UserModel { var user: User }
@Observable class SettingsModel { var settings: Settings }
@Observable class ItemsModel { var items: [Item] }
```

### Derive Don't Duplicate
Compute derived values rather than storing duplicates.

```swift
// Bad: Duplicate state
@State var items: [Item] = []
@State var enabledItems: [Item] = [] // Sync issues!

// Good: Derive when needed (cached)
var enabledItems: [Item] {
    items.filter { $0.isEnabled }
}
```

## Image Performance

### The Problem
- Large images consume memory
- Decoding happens on main thread
- Full-resolution images waste resources

### Solutions

**Downsample to Display Size**
```swift
func downsample(imageAt url: URL, to pointSize: CGSize, scale: CGFloat) -> UIImage? {
    let imageSourceOptions = [kCGImageSourceShouldCache: false] as CFDictionary
    guard let imageSource = CGImageSourceCreateWithURL(url as CFURL, imageSourceOptions) else { return nil }

    let maxDimensionInPixels = max(pointSize.width, pointSize.height) * scale
    let downsampleOptions = [
        kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceShouldCacheImmediately: true,
        kCGImageSourceCreateThumbnailWithTransform: true,
        kCGImageSourceThumbnailMaxPixelSize: maxDimensionInPixels
    ] as CFDictionary

    guard let downsampledImage = CGImageSourceCreateThumbnailAtIndex(imageSource, 0, downsampleOptions) else { return nil }
    return UIImage(cgImage: downsampledImage)
}
```

**Use AsyncImage Appropriately**
```swift
AsyncImage(url: imageURL) { phase in
    switch phase {
    case .success(let image):
        image.resizable().aspectRatio(contentMode: .fit)
    case .failure:
        Image(systemName: "photo")
    case .empty:
        ProgressView()
    @unknown default:
        EmptyView()
    }
}
```

## Layout Optimization

### Avoid Deep Nesting
Deep view hierarchies increase layout computation.

### Use Fixed Sizes When Known
```swift
// If size is known, specify it
Image("photo")
    .frame(width: 100, height: 100)
```

### Minimize GeometryReader
Only use when truly needed for responsive layouts.

## Verification

After making optimizations:
1. Re-profile with same test scenario
2. Compare body evaluation counts
3. Check frame timing improvements
4. Verify memory usage reduction
