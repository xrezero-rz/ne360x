# Hardware, CPU, Memory, and Multithreading

Verified against Microsoft Xbox 360 XDK 21256.17 (`xenon_hw_overview.htm`, `xenon_cpu_overview.htm`, `xenon_cpu_caches.htm`, `xenon_cpu_data_alignment.htm`, `xbox_360_memory_page_sizes.htm`, `system_resource_reservation.htm`, `xbox_360_memory_copy_functions.htm`).

## Core Hardware Specifications

| Subsystem | Specification |
| --- | --- |
| CPU | Custom IBM PowerPC (Xenon), 3 identical 64-bit cores at 3.2 GHz |
| Hardware threads | 2 SMT threads per core = 6 hardware threads total |
| Issue rate & peak | 2 instructions/cycle/core (19.2 billion instructions/sec peak), 115.2 GFLOPS total |
| Byte order | Big-Endian |
| L1 cache (per core) | 32 KB instruction (2-way, 51.2 GB/sec) + 32 KB data (4-way, 51.2 GB/sec) |
| L2 cache (shared) | 1 MB unified (8-way, 102.4 GB/sec); GPU can read directly from L2 |
| Cache line size | 128 bytes (4x original Xbox's 32-byte line) |
| Front side bus (FSB) | 10.8 GB/sec read, 10.8 GB/sec write |
| Registers (per thread) | 32x 64-bit GPR, 32x 64-bit FPR, 128x 128-bit VMX128 vector registers |
| Vector / Scalar FPU | 128-bit SIMD (VMX128, shared per core) + scalar float/double FPU (shared per core) |
| Main memory | 512 MB unified GDDR3 (retail / standard XDK); extra debug bank on XDK-GB / XDK S |
| GPU | 500 MHz ATI Xenos, 48 unified ALUs, 16 vertex fetch, 16 texture fetch, 10 MB EDRAM |
| Memory bandwidth | 22.4 GB/sec GPU-to-GDDR3, 256 GB/sec EDRAM, 10.8 GB/sec CPU-to-GPU fast path |
| OS kernel | Custom Microsoft Windows NT-based kernel |

Per-thread resources (registers, IP, LR, CTR, CR) have 6 independent copies. Per-core resources (L1 caches, VMX128 vector unit, scalar FPU) are shared by both SMT threads on that core.

## System and Xbox Guide Reservations

System reservations are fixed regardless of whether the Guide is visible, music is playing, or chat is active:

| Component | System Reservation |
| --- | --- |
| Memory | 32 MB (leaves ~480 MB for title on 512 MB consoles) |
| CPU | 4% overall |
| CPU Core 0 (threads 0-1) | **0%** (never interrupted by system) |
| CPU Cores 1-2 (threads 2-5) | 1 ms every 16.67 ms (60 Hz) or 1.2 ms every 20 ms (50 Hz) |
| GPU | Up to 6% overall; up to 0.33 ms/frame for notifications; up to 1 ms/frame when Guide is shown |
| Network | Up to 8 Kbps upstream and 8 Kbps downstream |
| Hard drive | ~2 GB (varies slightly by HDD size) |
| Memory units | 12 MB |

### Scheduling Implications

- Always place your main simulation loop, audio mixing critical path, or tight frame coordinator on **Core 0** (threads 0-1).
- The system always consumes the full 1 ms / 1.2 ms slice on threads 2-5 even if idle, and it **dirties L1 cache** on Cores 1-2 every VBI. L2 impact depends on Guide activity.
- Plan thread affinity explicitly with `XSetThreadProcessor` rather than letting the OS migrate hot loops onto Cores 1-2.

## Caches and Memory Performance

- **128-byte cache lines:** A cache miss fetches 128 bytes. Pack hot structs tightly (Structure-of-Arrays or hot/cold splitting) so sequential access uses every byte fetched.
- **Zeroing instead of read-for-ownership:** When overwriting full cache lines in write-back L2, use `__dcbz128` (cache-line zero) or prefetch destinations to avoid wasting bandwidth reading stale data from GDDR3.
- **L2-to-GPU streaming & locking:** The GPU can read directly out of L2 cache; see XDK topics `LockL2Cache` and `CPU_cache_overview` before locking L2 portions, because locking shrinks available L2 for CPU threads.
- **Write-combining memory:** Never read from write-combined memory; keep writes sequential and contiguous.
- **Memory copy/fill routines:** XDK provides 7 routines: `memcpy`, `XMemCpy`, `XMemCpy128`, `XMemCpyStreaming`, `memset`, `XMemSet`, and `XMemSet128`. Prefer `XMemCpy128`/`XMemSet128` for 128-byte-aligned large buffers and `XMemCpyStreaming` when you do not want to pollute L1/L2 cache with one-shot destination data.

## Data Alignment Rules (Critical)

RISC PowerPC does not forgive misalignment the way x86 does:

- **Natural alignment:** Align every variable to a multiple of its size (`short` = 2, `int`/`float` = 4, `__int64`/`double` = 8, VMX128 vectors = 16).
- **Integers:** Never trigger an alignment interrupt in cacheable memory, **but** crossing a **32-byte boundary** forces a microcode retry costing **40 to 60 CPU cycles**. Symptoms are mysteriously slow code and high microcoded-instruction counters.
- **VMX128 (`__lvx` / `__stvx`):** Always read/write 16-byte-aligned addresses. The hardware **silently ignores the bottom 4 address bits** instead of raising an interrupt, which corrupts data quietly if unaligned. For misaligned regular VMX loads, use `__lvsl` permutation patterns.
- **Big-Endian gotcha:** Multi-byte fields read from disk or network (`uint16_t`, `uint32_t`, `uint64_t`, `float`, `double`, UTF-16 `.zip` / BMP / RIFF / custom binary assets) must be byte-swapped if authored on x86/PC. Validate with bit-exact round-trip tests (see XDK `EndianSwapping` sample).

## MMU, ERAT, TLB, and Memory Page Sizes

- Each core has separate Instruction and Data Effective-to-Real Address Translation caches (**I-ERAT** and **D-ERAT**).
- Supported TLB page sizes: **4 KB**, **64 KB**, and **16 MB**.
- Every memory access uses a TLB entry, **including** physical allocations from `XPhysicalAlloc`.
- Exceeding ERAT/TLB capacity typically costs **5-10% performance**, and up to **>50%** in worst-case thrashing. Use **64 KB or 16 MB** pages for large arenas/textures/heaps rather than scattering small 4 KB mappings.

## Synchronization and Lockless Programming

- Xenon is weakly ordered and uses PowerPC `lwarx` / `stwcx.` reservations for atomics and interlocked operations.
- Avoid spinning blindly on shared cache lines (false sharing across 128-byte boundaries kills scaling across 3 cores). Pad contended atomic counters to 128 bytes.
- Never assume x86 acquire/release memory ordering; use explicit compiler/hardware barriers (`__lwsync`, `__sync`, XDK `Interlocked*` primitives) when writing lockless queues.
- See XDK white papers `lockless_programming.htm` and `coding_for_multiple_cores.htm` for barrier semantics.

## Development Kit Variants

- **Retail console:** 512 MB unified memory (480 MB title / 32 MB OS).
- **Standard XDK:** 512 MB unified memory + debug hardware (`xbdm.lib`, Xbox 360 Neighborhood).
- **XDK-GB and XDK S (early 2011+):** Second 512 MB debug memory bank (useful for early porting/prototyping and enhanced debugging). Never ship or distribute retail/RGH binaries requiring `/AdditionalTitleMemory:`.
