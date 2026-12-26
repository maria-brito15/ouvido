// Escreve o som do sistema na saída padrão: PCM 16 bits, mono, 48 kHz. Precisa de macOS 13+.
import AVFoundation
import Foundation
import ScreenCaptureKit

func falhar(_ mensagem: String) -> Never {
    FileHandle.standardError.write((mensagem + "\n").data(using: .utf8)!)
    exit(1)
}

final class Saida: NSObject, SCStreamOutput, SCStreamDelegate {
    func stream(_ stream: SCStream, didOutputSampleBuffer amostra: CMSampleBuffer,
                of tipo: SCStreamOutputType) {
        guard tipo == .audio, amostra.isValid else { return }
        try? amostra.withAudioBufferList { lista, _ in
            guard let canal = lista.first, let dados = canal.mData else { return }
            let total = Int(canal.mDataByteSize) / MemoryLayout<Float32>.size
            let origem = dados.assumingMemoryBound(to: Float32.self)
            var pcm = [Int16](repeating: 0, count: total)
            for i in 0..<total {
                pcm[i] = Int16(max(-1, min(1, origem[i])) * 32767)
            }
            let bytes = pcm.withUnsafeBufferPointer { Data(buffer: $0) }
            do { try FileHandle.standardOutput.write(contentsOf: bytes) } catch { exit(0) }
        }
    }

    func stream(_ stream: SCStream, didStopWithError error: Error) {
        falhar(error.localizedDescription)
    }
}

let saida = Saida()
var fluxo: SCStream?

Task {
    do {
        let conteudo = try await SCShareableContent.excludingDesktopWindows(false, onScreenWindowsOnly: false)
        guard let tela = conteudo.displays.first else { falhar("Nenhuma tela encontrada.") }
        let config = SCStreamConfiguration()
        config.capturesAudio = true
        config.sampleRate = 48000
        config.channelCount = 1
        // só o áudio interessa: o vídeo fica no mínimo possível
        config.width = 2
        config.height = 2
        config.minimumFrameInterval = CMTime(value: 1, timescale: 1)
        let filtro = SCContentFilter(display: tela, excludingWindows: [])
        let novo = SCStream(filter: filtro, configuration: config, delegate: saida)
        let fila = DispatchQueue(label: "ouvido.audio")
        try novo.addStreamOutput(saida, type: .screen, sampleHandlerQueue: fila)
        try novo.addStreamOutput(saida, type: .audio, sampleHandlerQueue: fila)
        try await novo.startCapture()
        fluxo = novo
    } catch {
        falhar(error.localizedDescription)
    }
}
dispatchMain()
