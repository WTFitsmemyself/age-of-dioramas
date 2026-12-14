import AppKit
import SwiftUI

@main
struct AoE2PreviewzApp: App {
    init() {
        // Ensure the SwiftPM executable appears as a regular foreground macOS app window
        NSApplication.shared.setActivationPolicy(.regular)
        NSApplication.shared.activate(ignoringOtherApps: true)
    }

    var body: some Scene {
        WindowGroup {
            ContentView()
                .frame(minWidth: 960, minHeight: 660)
        }
        .windowStyle(.titleBar)
    }
}
