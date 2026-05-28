import numpy as np
import librosa
from sklearn.preprocessing import normalize
import os

class AudioDSPPipeline:
    def __init__(self, sample_rate=22050, n_mfcc=20):
        self.sample_rate = sample_rate
        self.n_mfcc = n_mfcc

    def extract_features(self, audio_path: str) -> dict:
        """
        Ingests a raw audio file path, performs downsampling, 
        and extracts normalized timbral, harmonic, and brightness vectors.
        """
        try:
            y, sr = librosa.load(audio_path, sr=self.sample_rate, mono=True)
            
            if len(y) == 0:
                raise ValueError("Empty audio payload received.")

            # 1. Extract Timbral Envelope (20 dimensions)
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.n_mfcc)
            mfccs_mean = np.mean(mfccs, axis=1)

            # 2. Extract Harmonic Footprint (12 dimensions)
            chroma = librosa.feature.chroma_stft(y=y, sr=sr)
            chroma_mean = np.mean(chroma, axis=1)

            # 3. Extract Spectral Brightness (1 dimension)
            spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
            centroid_mean = np.mean(spectral_centroid)

            # Concatenate features into a unified raw array (33 dimensions)
            raw_vector = np.concatenate([mfccs_mean, chroma_mean, [centroid_mean]])
            
            # Normalize vector to optimize for Cosine similarity execution
            normalized_vector = normalize(raw_vector.reshape(1, -1))[0].tolist()

            return {
                "embedding": normalized_vector,
                "spectral_centroid": float(centroid_mean),
                "is_bright": bool(centroid_mean > 2500) # Threshold indicator
            }
        except Exception as e:
            raise RuntimeError(f"DSP transformation error: {str(e)}")
