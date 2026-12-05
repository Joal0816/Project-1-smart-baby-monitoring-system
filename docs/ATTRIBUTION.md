# Attribution and third-party notices

This project combines original application code with vendor SDKs, public
models, and evaluation data. The list below identifies the sources used in the
submitted tree. License texts remain with the upstream packages.

| Component | Source | License / use |
|---|---|---|
| STM32CubeF4 HAL, CMSIS device files, FreeRTOS kernel, lwIP, mbedTLS | STMicroelectronics STM32CubeF4 package, installed through PlatformIO | Vendor SDK licenses; compiled as middleware, not relicensed |
| RT-Spark / Spark-1 board support knowledge and pin map | RT-Thread `sdk-bsp-stm32f407-spark` and the official board manual | Used as hardware reference; HAL application code is original |
| YAMNet and AudioSet class map | TensorFlow Hub `google/yamnet/1` | Apache-2.0 model; backend inference only |
| ESC-50 evaluation audio | Karol J. Piczak, `https://github.com/karolpiczak/ESC-50` | CC BY-NC 3.0; audio kept outside Git, metadata/results only |
| AndroidX, Jetpack Compose, Kotlin coroutines | Google / JetBrains | Apache-2.0 |
| FastAPI, Uvicorn, Pydantic | Sebastián Ramírez and contributors | MIT / BSD-style |
| Caddy | Caddy project | Apache-2.0 |
| LCD font table | Comment in `firmware/src/display_font.h` records the source | Retained with its notice |

The cry classifier is a pretrained YAMNet adapter, not a model trained by this
project. ESC-50 is used only for classroom evaluation and is not redistributed
in this repository. No third-party source file is copied into `firmware/src`
without a source and license note.

If a future revision adds code from a public example, record the URL, author,
license, and the exact file/function adapted here before submission.
