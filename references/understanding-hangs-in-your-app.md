# Understanding Hangs in Your App

## What is a Hang?

A hang occurs when your app's main thread is blocked and cannot process user input or update the UI. Users perceive this as the app being frozen or unresponsive.

### Hang Thresholds
- **Micro-hang**: 100-250ms (noticeable delay)
- **Hang**: 250ms-500ms (clearly frozen)
- **Severe hang**: 500ms+ (may trigger watchdog)

## Causes of Hangs

### 1. Synchronous Work on Main Thread
```swift
// Bad: Blocking main thread
func loadData() {
    let data = try! Data(contentsOf: url) // Blocks!
    processData(data)
}

// Good: Move to background
func loadData() async {
    let data = try? await URLSession.shared.data(from: url)
    await MainActor.run {
        processData(data)
    }
}
```

### 2. Lock Contention
When the main thread waits for a lock held by another thread.

### 3. Expensive Layout
Complex view hierarchies or repeated layout passes.

### 4. Image Decoding
Large images decoded synchronously on main thread.

### 5. File I/O
Reading/writing files blocks until complete.

### 6. Database Queries
Synchronous database operations on main thread.

## Detecting Hangs

### In Xcode
- Thread Sanitizer can detect some blocking patterns
- Main Thread Checker identifies API misuse

### In Instruments
- **Time Profiler**: Shows call stacks during hangs
- **System Trace**: Shows thread blocking and scheduling
- **Hangs instrument**: Specifically tracks hang events

### MetricKit
```swift
class MetricsManager: NSObject, MXMetricManagerSubscriber {
    func didReceive(_ payloads: [MXMetricPayload]) {
        for payload in payloads {
            if let hangMetrics = payload.applicationExitMetrics?.hangDiagnostics {
                // Analyze hang data
            }
        }
    }
}
```

## SwiftUI-Specific Hangs

### View Body Taking Too Long
```swift
// Problematic: Heavy computation in body
var body: some View {
    let processed = items.map { expensiveOperation($0) } // Hang!
    List(processed) { item in
        Row(item)
    }
}
```

### Synchronous Data Loading
```swift
// Problematic: Fetching in onAppear
.onAppear {
    let data = fetchDataSync() // Hang!
    self.items = data
}

// Better: Use task
.task {
    let data = await fetchDataAsync()
    self.items = data
}
```

## Prevention Strategies

### 1. Async/Await
Use Swift concurrency for all I/O and heavy computation.

### 2. Background Processing
```swift
Task.detached(priority: .userInitiated) {
    let result = await heavyComputation()
    await MainActor.run {
        self.result = result
    }
}
```

### 3. Lazy Loading
Load data on demand rather than upfront.

### 4. Caching
Cache expensive computations and decoded images.

### 5. Throttling
Limit frequency of expensive operations.

## Debugging Workflow

1. **Reproduce**: Identify exact steps to trigger hang
2. **Profile**: Capture with Time Profiler
3. **Analyze**: Find blocking call in stack trace
4. **Fix**: Move work off main thread
5. **Verify**: Confirm hang is resolved

## Related Resources

- [WWDC21: Understand and eliminate hangs](https://developer.apple.com/videos/play/wwdc2021/10258/)
- [MetricKit Documentation](https://developer.apple.com/documentation/metrickit)
