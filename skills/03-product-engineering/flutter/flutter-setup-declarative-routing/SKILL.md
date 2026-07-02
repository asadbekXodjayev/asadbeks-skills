# Flutter Declarative Routing Guide

This documentation provides a comprehensive guide for implementing routing and deep linking in Flutter applications using the `go_router` package.

## Key Takeaways

**Core Architecture**: The guide establishes `go_router` as the primary routing solution, featuring three main components: `GoRouter` (configuration), `GoRoute` (standard routes), and `StatefulShellRoute` (persistent UI shells with state management).

**Web URL Strategy**: The documentation emphasizes removing the `#` fragment from web URLs through `usePathUrlStrategy()` to enable clean deep linking across platforms.

**Platform-Specific Setup**: Deep linking requires distinct configurations—Android needs manifest intent filters and `assetlinks.json` hosting, while iOS requires `Info.plist` modifications, entitlements, and `apple-app-site-association` files.

**Nested Navigation Pattern**: The implementation uses `StatefulShellRoute.indexedStack` with `StatefulShellBranch` instances to maintain separate navigation stacks for features like bottom navigation bars.

**Navigation Methods**: The guide provides both declarative (`context.go()`) and imperative (`context.push()`) approaches for route transitions, along with named route navigation using path parameters.

The structured workflow format with task checklists helps developers implement routing systematically, from initial app scaffolding through platform validation testing.
