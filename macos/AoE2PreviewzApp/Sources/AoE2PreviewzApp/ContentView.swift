import AppKit
import SwiftUI
import UniformTypeIdentifiers

@MainActor
final class PreviewViewModel: ObservableObject {
    @Published var maps: [DiscoveredMapItem] = []
    @Published var selectedMap: DiscoveredMapItem?
    @Published var searchText: String = ""
    @Published var categoryFilter: String = "all"

    @Published var style: RenderStyleOption = .diorama
    @Published var players: Int = 4
    @Published var mapSize: MapSizeOption = .medium
    @Published var seed: Int = 42
    @Published var showTitle: Bool = true
    @Published var showResources: Bool = true
    @Published var showBadges: Bool = true

    @Published var steamDir: URL?
    @Published var previewImage: NSImage?
    @Published var lastResult: RenderResultPayload?
    @Published var isRendering: Bool = false
    @Published var errorMessage: String?

    private let bridge = EngineBridge()
    private var renderTask: Task<Void, Never>?

    var filteredMaps: [DiscoveredMapItem] {
        maps.filter { item in
            let matchesCat = categoryFilter == "all" || item.category == categoryFilter
            let matchesSearch = searchText.isEmpty || item.name.localizedCaseInsensitiveContains(searchText)
            return matchesCat && matchesSearch
        }
    }

    func loadMaps() async {
        errorMessage = nil
        do {
            let found = try await bridge.listMaps(steamDir: steamDir)
            self.maps = found
            if selectedMap == nil || !found.contains(where: { $0.id == selectedMap?.id }) {
                self.selectedMap = found.first
            }
            triggerRender()
        } catch {
            self.errorMessage = error.localizedDescription
        }
    }

    func rerollSeed() {
        seed = Int.random(in: 1...999_999)
        triggerRender()
    }

    func triggerRender() {
        guard let map = selectedMap else { return }
        renderTask?.cancel()
        renderTask = Task {
            isRendering = true
            errorMessage = nil
            let tmpFile = FileManager.default.temporaryDirectory
                .appendingPathComponent("aoe2previewz_\(map.id)_\(style.rawValue)_\(seed).png")
            do {
                let payload = try await bridge.renderPreview(
                    map: map,
                    style: style,
                    players: players,
                    size: mapSize,
                    seed: seed,
                    showTitle: showTitle,
                    showResources: showResources,
                    showBadges: showBadges,
                    steamDir: steamDir,
                    outputURL: tmpFile
                )
                if Task.isCancelled { return }
                self.lastResult = payload
                self.previewImage = NSImage(contentsOfFile: payload.output)
            } catch {
                if !Task.isCancelled {
                    self.errorMessage = error.localizedDescription
                }
            }
            isRendering = false
        }
    }

    func chooseSteamFolder() {
        let panel = NSOpenPanel()
        panel.title = "Select AoE2:DE Install or Random Map Scripts Folder"
        panel.canChooseDirectories = true
        panel.canChooseFiles = false
        panel.allowsMultipleSelection = false
        if panel.runModal() == .OK, let url = panel.url {
            self.steamDir = url
            Task { await loadMaps() }
        }
    }

    func exportPNG() {
        guard let result = lastResult else { return }
        let panel = NSSavePanel()
        panel.title = "Export High-Resolution Map Preview"
        panel.allowedContentTypes = [.png]
        panel.nameFieldStringValue = "\(result.mapId)_\(result.style)_seed\(seed).png"
        if panel.runModal() == .OK, let dest = panel.url {
            let src = URL(fileURLWithPath: result.output)
            try? FileManager.default.removeItem(at: dest)
            do {
                try FileManager.default.copyItem(at: src, to: dest)
            } catch {
                errorMessage = "Export failed: \(error.localizedDescription)"
            }
        }
    }
}

struct ContentView: View {
    @StateObject private var vm = PreviewViewModel()

    var body: some View {
        NavigationSplitView {
            sidebar
        } detail: {
            detailStage
        }
        .navigationTitle("AoE2Previewz")
        .toolbar {
            ToolbarItemGroup(placement: .principal) {
                Picker("Style", selection: $vm.style) {
                    ForEach(RenderStyleOption.allCases) { opt in
                        Label(opt.label, systemImage: opt.systemImage).tag(opt)
                    }
                }
                .pickerStyle(.segmented)
                .frame(width: 280)
            }

            ToolbarItemGroup(placement: .primaryAction) {
                Button {
                    vm.rerollSeed()
                } label: {
                    Label("Reroll Seed", systemImage: "dice")
                }
                .help("Generate a new random map seed")

                Button {
                    vm.exportPNG()
                } label: {
                    Label("Export PNG", systemImage: "square.and.arrow.up")
                }
                .disabled(vm.lastResult == nil)
            }
        }
        .task {
            await vm.loadMaps()
        }
        .onChange(of: vm.selectedMap) { _, _ in vm.triggerRender() }
        .onChange(of: vm.style) { _, _ in vm.triggerRender() }
        .onChange(of: vm.players) { _, _ in vm.triggerRender() }
        .onChange(of: vm.mapSize) { _, _ in vm.triggerRender() }
        .onChange(of: vm.showTitle) { _, _ in vm.triggerRender() }
        .onChange(of: vm.showResources) { _, _ in vm.triggerRender() }
        .onChange(of: vm.showBadges) { _, _ in vm.triggerRender() }
    }

    private var sidebar: some View {
        VStack(spacing: 0) {
            Picker("Category", selection: $vm.categoryFilter) {
                Text("All").tag("all")
                Text("Official").tag("official")
                Text("Real World").tag("real_world")
                Text("Special").tag("special")
            }
            .pickerStyle(.segmented)
            .padding([.horizontal, .top], 10)
            .padding(.bottom, 6)

            List(vm.filteredMaps, selection: $vm.selectedMap) { item in
                HStack {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(item.name)
                            .font(.headline)
                        Text(item.source)
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    Spacer()
                    Text(item.category.replacingOccurrences(of: "_", with: " "))
                        .font(.caption2.weight(.semibold))
                        .padding(.horizontal, 6)
                        .padding(.vertical, 2)
                        .background(.quaternary, in: Capsule())
                }
                .tag(item)
            }
            .searchable(text: $vm.searchText, placement: .sidebar, prompt: "Filter maps")

            Divider()

            HStack(spacing: 8) {
                Button {
                    vm.chooseSteamFolder()
                } label: {
                    Label("Steam Folder…", systemImage: "folder")
                        .font(.caption)
                }
                .buttonStyle(.bordered)

                Spacer()

                Button {
                    Task { await vm.loadMaps() }
                } label: {
                    Image(systemName: "arrow.clockwise")
                }
                .buttonStyle(.bordered)
                .help("Rescan AoE2:DE maps")
            }
            .padding(10)
        }
        .navigationSplitViewColumnWidth(min: 220, ideal: 260, max: 340)
    }

    private var detailStage: some View {
        VStack(spacing: 0) {
            // Quick configuration bar
            HStack(spacing: 14) {
                Picker("Players", selection: $vm.players) {
                    ForEach(2...8, id: \.self) { count in
                        Text("\(count) Players").tag(count)
                    }
                }
                .frame(width: 130)

                Picker("Size", selection: $vm.mapSize) {
                    ForEach(MapSizeOption.allCases) { sz in
                        Text(sz.label).tag(sz)
                    }
                }
                .frame(width: 120)

                HStack(spacing: 4) {
                    Text("Seed:")
                        .foregroundStyle(.secondary)
                    TextField("Seed", value: $vm.seed, format: .number)
                        .textFieldStyle(.roundedBorder)
                        .frame(width: 82)
                        .onSubmit { vm.triggerRender() }
                }

                Divider().frame(height: 18)

                Toggle("Title", isOn: $vm.showTitle)
                Toggle("Resources", isOn: $vm.showResources)
                Toggle("Badges", isOn: $vm.showBadges)

                Spacer()
            }
            .font(.subheadline)
            .padding(.horizontal, 14)
            .padding(.vertical, 8)
            .background(.bar)

            Divider()

            // Preview viewport
            ZStack {
                Color(nsColor: .windowBackgroundColor)

                if let img = vm.previewImage {
                    Image(nsImage: img)
                        .resizable()
                        .aspectRatio(contentMode: .fit)
                        .clipShape(RoundedRectangle(cornerRadius: 10))
                        .shadow(color: .black.opacity(0.35), radius: 14, y: 6)
                        .padding(18)
                } else if !vm.isRendering {
                    ContentUnavailableView(
                        "Select a Map",
                        systemImage: "map",
                        description: Text("Pick a map from the sidebar to generate a stylized preview.")
                    )
                }

                if vm.isRendering {
                    ProgressView("Sculpting preview…")
                        .padding(16)
                        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)

            if let err = vm.errorMessage {
                HStack {
                    Image(systemName: "exclamationmark.triangle.fill")
                        .foregroundStyle(.yellow)
                    Text(err)
                        .font(.caption)
                        .lineLimit(2)
                    Spacer()
                }
                .padding(.horizontal, 14)
                .padding(.vertical, 6)
                .background(.red.opacity(0.14))
            }

            if let res = vm.lastResult {
                Divider()
                HStack(spacing: 18) {
                    Text(res.name).fontWeight(.semibold)
                    Text("Water \(String(format: "%.1f", res.stats.waterPct))%")
                    Text("Forest \(String(format: "%.1f", res.stats.forestPct))%")
                    Text("Peak Elev \(String(format: "%.1f", res.stats.maxElevation))")
                    Text("\(res.stats.objects) objects")
                    Spacer()
                    Text("Rendered in \(String(format: "%.2f", res.elapsedSeconds))s")
                        .foregroundStyle(.secondary)
                }
                .font(.caption)
                .padding(.horizontal, 14)
                .padding(.vertical, 7)
                .background(.bar)
            }
        }
    }
}
