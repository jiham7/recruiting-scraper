Location: New York On Site

## THE OPPORTUNITY

We're building a standardized market making platform for top Solana projects — think transparent, programmatic liquidity provision at scale. Our system handles native token pools, automated performance tracking, and real-time KPI monitoring with instant refunds when thresholds aren't met. We need a frontend engineer who can architect dashboards and operational tools that process megabits per second of compressed data while maintaining a snappy, responsive experience for both internal operations and client-facing performance monitoring. You'll own significant parts of the frontend architecture for a system that's disrupting how DeFi projects access liquidity.

---

## REQUIRED EXPERTISE

### High-Performance Data Processing

Building systems handling megabits/sec of compressed data. Efficient batch update mechanisms for real-time streams. Pure functional components with minimal re-render overhead. Deep understanding of React rendering lifecycle and performance. Immutable data structures and efficient state diffing.

### WebSocket & Real-Time Systems

Production WebSocket experience at scale. Robust connection/reconnection logic with exponential backoff. Replay mechanisms for large datasets after reconnection. WebSocket framing and compression (permessage-deflate).

### Performance Profiling & Optimization

Advanced profiling with Chrome DevTools flame graphs. Systematic bottleneck identification and resolution. Deep browser rendering pipeline knowledge (layout, paint, composite). React DevTools Profiler mastery. Web Vitals optimization (LCP, FID, CLS, INP).

### Data Visualization

Experience with complex charting libraries (D3.js, Recharts, or similar). Real-time updating visualizations without performance degradation. Canvas vs SVG tradeoffs for different use cases. Financial/trading data visualization experience highly valued.

### Serialization & Architecture

Serialization/deserialization performance optimization. Web Workers for offloading heavy computation. SharedArrayBuffer and multi-threaded JavaScript. Multi-tab synchronization via BroadcastChannel.

### Full-Stack Frontend

Comfortable across API/WebSocket server layer. Serialization formats (JSON, MessagePack, Protocol Buffers). Strong TypeScript with advanced type system knowledge.

---

## WHAT MAKES YOU STAND OUT

- Built real-time dashboards for trading, DeFi protocols, or market making operations
- Experience with time-series data, live feeds, or streaming pipelines in crypto/finance
- Optimized applications handling millions of data points in the browser
- WebAssembly knowledge and when to use it for performance
- Strong opinions on simplicity and avoiding over-engineering
- Understanding of Solana ecosystem, liquidity provision, or market making mechanics

---

## PROBLEMS YOU'LL SOLVE

- Build live performance dashboards showing trading spreads, liquidity depth, and KPI metrics for multiple token pools simultaneously
- Render 100+ updates/sec without dropping frames — batching, virtualization, selective rendering
- Handle WebSocket disconnections gracefully with robust reconnection and state replay (critical for financial data)
- Keep multiple browser tabs synchronized with minimal overhead
- Build interfaces that feel instant despite massive data volumes
- Create operational tools for managing smart contract interactions, pool configurations, and automated refund mechanisms