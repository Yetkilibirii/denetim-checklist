# SwiftUI View Performance Audit

> Audit SwiftUI view performance end-to-end, from instrumentation and baselining to root-cause analysis and concrete remediation steps.

**Weekly Installs:** 160

---

## Workflow Decision Tree

| Condition | Action |
|-----------|--------|
| User provides code | Start with **Code-First Review** |
| User only describes symptoms | Ask for minimal code/context, then do **Code-First Review** |
| Code review is inconclusive | Go to **Guide the User to Profile** and ask for a trace or screenshots |

---

## 1. Code-First Review

### Collect
- [ ] Target view/feature code
- [ ] Data flow: state, environment, observable models
- [ ] Symptoms and reproduction steps

### Focus Areas
- [ ] View invalidation storms from broad state changes
- [ ] Unstable identity in lists (id churn, UUID() per render)
- [ ] Heavy work in body (formatting, sorting, image decoding)
- [ ] Layout thrash (deep stacks, GeometryReader, preference chains)
- [ ] Large images without downsampling or resizing
- [ ] Over-animated hierarchies (implicit animations on large trees)

### Outputs
- Likely root causes with code references
- Suggested fixes and refactors
- If needed, a minimal repro or instrumentation suggestion

---

## 2. Guide the User to Profile

### Explain how to collect data with Instruments:

- [ ] Use the SwiftUI template in Instruments (Release build)
- [ ] Reproduce the exact interaction (scroll, navigation, animation)
- [ ] Capture SwiftUI timeline and Time Profiler
- [ ] Export or screenshot the relevant lanes and the call tree

### Ask for:
- Trace export or screenshots of SwiftUI lanes + Time Profiler call tree
- Device/OS/build configuration

---

## 3. Analyze and Diagnose

### Prioritize likely SwiftUI culprits:
- [ ] View invalidation storms from broad state changes
- [ ] Unstable identity in lists (id churn, UUID() per render)
- [ ] Heavy work in body (formatting, sorting, image decoding)
- [ ] Layout thrash (deep stacks, GeometryReader, preference chains)
- [ ] Large images without downsampling or resizing
- [ ] Over-animated hierarchies (implicit animations on large trees)

### Output
Summarize findings with evidence from traces/logs.

---

## 4. Remediate

### Apply targeted fixes:

| Fix | Actions |
|-----|---------|
| **Narrow state scope** | @State/@Observable closer to leaf views |
| **Stabilize identities** | For ForEach and lists |
| **Move heavy work out of body** | Precompute, cache, @State |
| **Use equatable()** | Or value wrappers for expensive subtrees |
| **Downsample images** | Before rendering |
| **Reduce layout complexity** | Use fixed sizing where possible |

---

## 5. Verify

- [ ] Ask the user to re-run the same capture
- [ ] Compare with baseline metrics
- [ ] Summarize the delta (CPU, frame drops, memory peak) if provided

---

## Common Code Smells (and Fixes)

### Expensive formatters in body

**Problem:**
```swift
var body: some View {
    let number = NumberFormatter() // slow allocation
    let measure = MeasurementFormatter() // slow allocation
    Text(measure.string(from: .init(value: meters, unit: .meters)))
}
```

**Fix:** Cache formatters in a model or dedicated helper:
```swift
final class DistanceFormatter {
    static let shared = DistanceFormatter()
    let number = NumberFormatter()
    let measure = MeasurementFormatter()
}
```

---

### Computed properties that do heavy work

**Problem:**
```swift
var filtered: [Item] {
    items.filter { $0.isEnabled } // runs on every body eval
}
```

**Fix:** Precompute or cache on change:
```swift
@State private var filtered: [Item] = []
// update filtered when inputs change
```

---

### Sorting/filtering in body or ForEach

**Problem:**
```swift
List {
    ForEach(items.sorted(by: sortRule)) { item in
        Row(item)
    }
}
```

**Fix:** Sort once before view updates:
```swift
let sortedItems = items.sorted(by: sortRule)
```

---

### Inline filtering in ForEach

**Problem:**
```swift
ForEach(items.filter { $0.isEnabled }) { item in
    Row(item)
}
```

**Fix:** Use a prefiltered collection with stable identity.

---

### Unstable identity

**Problem:**
```swift
ForEach(items, id: \.self) { item in
    Row(item)
}
```

**Fix:** Avoid `id: \.self` for non-stable values; use a stable ID.

---

### Image decoding on the main thread

**Problem:**
```swift
Image(uiImage: UIImage(data: data)!)
```

**Fix:** Decode/downsample off the main thread and store the result.

---

### Broad dependencies in observable models

**Problem:**
```swift
@Observable class Model {
    var items: [Item] = []
}

var body: some View {
    Row(isFavorite: model.items.contains(item))
}
```

**Fix:** Use granular view models or per-item state to reduce update fan-out.

---

## Outputs

Provide:
- [ ] A short metrics table (before/after if available)
- [ ] Top issues (ordered by impact)
- [ ] Proposed fixes with estimated effort

---

## References

- [Optimizing SwiftUI performance with Instruments](../references/optimizing-swiftui-performance-instruments.md)
- [Understanding and improving SwiftUI performance](../references/understanding-improving-swiftui-performance.md)
- [Understanding hangs in your app](../references/understanding-hangs-in-your-app.md)
- [Demystify SwiftUI performance (WWDC23)](../references/demystify-swiftui-performance-wwdc23.md)
