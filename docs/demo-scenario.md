# 2-minute demo

1. Start Kafka, backend and simulator. Show live road telemetry in the dashboard and Kafka UI.
2. Click **Dispatch ambulance**. The backend receives the event and emits a route decision.
3. Click **Inject accident on R2**. The road becomes blocked in the live state.
4. Click **Recalculate safest route**. The planner excludes blocked roads and emits a new route.
5. Show the route decision topic and the simulator's received action in the terminal.

The displayed network, congestion, route and ETA are simulated. Avoid presenting simulated time savings as measured real-world outcomes.
