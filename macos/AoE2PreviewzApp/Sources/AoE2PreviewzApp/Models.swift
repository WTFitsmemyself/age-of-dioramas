import Foundation

enum RenderStyleOption: String, CaseIterable, Identifiable, Sendable {
    case diorama
    case parchment
    case tactical

    var id: String { rawValue }

    var label: String {
        switch self {
        case .diorama: return "Diorama"
        case .parchment: return "Parchment"
        case .tactical: return "Tactical"
        }
    }

    var systemImage: String {
        switch self {
        case .diorama: return "cube.transparent"
        case .parchment: return "map"
        case .tactical: return "scope"
        }
    }
}

enum MapSizeOption: String, CaseIterable, Identifiable, Sendable {
    case tiny
    case small
    case medium
    case normal
    case large
    case giant

    var id: String { rawValue }

    var label: String {
        rawValue.capitalized
    }
}

struct DiscoveredMapItem: Identifiable, Codable, Hashable, Sendable {
    let id: String
    let name: String
    let path: String
    let category: String
    let source: String
    let extensionName: String

    enum CodingKeys: String, CodingKey {
        case id, name, path, category, source
        case extensionName = "extension"
    }
}

struct RenderStats: Codable, Sendable {
    let waterPct: Double
    let forestPct: Double
    let maxElevation: Double
    let objects: Int
    let cliffs: Int

    enum CodingKeys: String, CodingKey {
        case waterPct = "water_pct"
        case forestPct = "forest_pct"
        case maxElevation = "max_elevation"
        case objects
        case cliffs
    }
}

struct RenderResultPayload: Codable, Sendable {
    let mapId: String
    let name: String
    let style: String
    let output: String
    let width: Int
    let height: Int
    let elapsedSeconds: Double
    let stats: RenderStats
    let warnings: [String]

    enum CodingKeys: String, CodingKey {
        case mapId = "map_id"
        case name, style, output, width, height, stats, warnings
        case elapsedSeconds = "elapsed_seconds"
    }
}
