from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import SimulationRequest, SimulationResult

router = APIRouter(prefix="/api/simulation", tags=["Network Time Machine"])

# Simulation scenarios
SCENARIOS = {
    "traffic_spike": {
        "description": "Simulate 200% traffic increase",
        "impact": {
            "latency_increase": "+150ms",
            "packet_loss": "+12%",
            "congestion": "High"
        }
    },
    "router_failure": {
        "description": "Simulate complete router failure",
        "impact": {
            "services_affected": "All connected branches",
            "failover_time": "45 seconds",
            "packet_loss": "100% during failover"
        }
    },
    "fiber_cut": {
        "description": "Simulate physical fiber cut",
        "impact": {
            "link_down": "Primary MPLS",
            "failover_time": "30 seconds",
            "latency_increase": "+25ms"
        }
    },
    "link_congestion": {
        "description": "Simulate link congestion at 95%",
        "impact": {
            "latency_increase": "+80ms",
            "packet_loss": "+5%",
            "jitter_increase": "+15ms"
        }
    }
}

TIME_MULTIPLIERS = {
    "+15m": 15,
    "+30m": 30,
    "+1h": 60,
    "+6h": 360,
    "+24h": 1440
}


@router.post("/run", response_model=SimulationResult)
def run_simulation(request: SimulationRequest, db: Session = Depends(get_db)):
    mode = request.mode
    scenario = request.scenario

    # Get scenario impact
    scenario_data = SCENARIOS.get(scenario, SCENARIOS["traffic_spike"])
    time_minutes = TIME_MULTIPLIERS.get(mode, 60)

    # Calculate predicted impact based on time
    time_factor = time_minutes / 60  # Normalize to 1 hour

    predicted_impact = {
        "scenario": scenario,
        "description": scenario_data["description"],
        "time_ahead": mode,
        "predicted_effects": {
            "latency_ms": scenario_data["impact"].get("latency_increase", "N/A"),
            "packet_loss_percent": scenario_data["impact"].get("packet_loss", "N/A"),
            "congestion_level": scenario_data["impact"].get("congestion", "N/A"),
            "services_affected": scenario_data["impact"].get("services_affected", "N/A"),
            "failover_time": scenario_data["impact"].get("failover_time", "N/A")
        },
        "severity": "high" if time_factor > 6 else "medium" if time_factor > 1 else "low"
    }

    # Determine affected sites based on scenario
    affected_sites = _get_affected_sites(scenario)

    # Calculate recovery time
    recovery_time = _get_recovery_time(scenario)

    # Generate alternative routes
    alternative_routes = _get_alternative_routes(scenario)

    return SimulationResult(
        mode=mode,
        scenario=scenario,
        predicted_impact=predicted_impact,
        affected_sites=affected_sites,
        recovery_time_minutes=recovery_time,
        alternative_routes=alternative_routes
    )


@router.get("/scenarios")
def get_available_scenarios():
    """List all available simulation scenarios"""
    return [
        {"id": key, "description": val["description"]}
        for key, val in SCENARIOS.items()
    ]


@router.get("/time-modes")
def get_time_modes():
    """List all available time multipliers"""
    return [
        {"id": mode, "minutes": minutes}
        for mode, minutes in TIME_MULTIPLIERS.items()
    ]


def _get_affected_sites(scenario: str) -> list:
    scenarios = {
        "traffic_spike": ["Pune-Branch-12", "Mumbai-Branch-08", "Delhi-Branch-15"],
        "router_failure": ["All Delhi Region Sites", "15 Branch Offices"],
        "fiber_cut": ["Bangalore-DC2", "Chennai-Branch-05"],
        "link_congestion": ["Mumbai-Branch-01", "Mumbai-Branch-02", "Mumbai-Branch-03"]
    }
    return scenarios.get(scenario, [])


def _get_recovery_time(scenario: str) -> float:
    times = {
        "traffic_spike": 15.0,
        "router_failure": 4.5,
        "fiber_cut": 180.0,
        "link_congestion": 30.0
    }
    return times.get(scenario, 60.0)


def _get_alternative_routes(scenario: str) -> list:
    routes = {
        "traffic_spike": [
            {"from": "R3-Mumbai", "to": "R8-Delhi", "path": "R3→R8→R15", "latency": "+12ms"},
            {"from": "R12-Bangalore", "to": "R9-Hyderabad", "path": "R12→R10→R9", "latency": "+8ms"}
        ],
        "router_failure": [
            {"from": "R7-Delhi", "to": "R8-Delhi", "path": "Direct backup", "latency": "+5ms"},
            {"from": "R7-Delhi", "to": "R15-Mumbai", "path": "R7→R15→R3", "latency": "+25ms"}
        ],
        "fiber_cut": [
            {"from": "Bangalore-DC2", "to": "Mumbai-DC1", "path": "Alternate MPLS", "latency": "+30ms"},
            {"from": "Bangalore-DC2", "to": "Mumbai-DC1", "path": "Internet VPN", "latency": "+45ms"}
        ],
        "link_congestion": [
            {"from": "R3-Mumbai", "to": "R7-Delhi", "path": "R3→R8→R15→R7", "latency": "+18ms"},
            {"from": "R12-Bangalore", "to": "R7-Delhi", "path": "R12→R10→R9→R7", "latency": "+22ms"}
        ]
    }
    return routes.get(scenario, [])