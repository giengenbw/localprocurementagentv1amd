from dataclasses import dataclass
@dataclass(frozen=True)
class HardwareProfile: ram_gb:float; free_disk_gb:float; dedicated_vram_gb:float=0; cpu_cores:int=6
@dataclass(frozen=True)
class ModelProfile: name:str; filename:str; url:str; size_gb:float; context:int; threads:int
def select_model(h):
 if h.ram_gb>=12 and h.free_disk_gb>=4:return ModelProfile("Qwen3-1.7B Q4_K_M","Qwen3-1.7B-Q4_K_M.gguf","https://huggingface.co/ggml-org/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q4_K_M.gguf",1.28,4096,min(max(h.cpu_cores,2),8))
 return ModelProfile("Qwen3-0.6B Q4_K_M","Qwen3-0.6B-Q4_K_M.gguf","https://huggingface.co/ggml-org/Qwen3-0.6B-GGUF/resolve/main/Qwen3-0.6B-Q4_K_M.gguf",.5,3072,min(max(h.cpu_cores,2),6))
