// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "AoE2PreviewzApp",
    platforms: [
        .macOS(.v14)
    ],
    products: [
        .executable(name: "AoE2PreviewzApp", targets: ["AoE2PreviewzApp"])
    ],
    targets: [
        .executableTarget(
            name: "AoE2PreviewzApp",
            path: "Sources/AoE2PreviewzApp"
        )
    ]
)
