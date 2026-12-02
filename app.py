
import math
import statistics

from fastapi import FastAPI, HTTPException
from x402.http import (
    FacilitatorConfig,
    HTTPFacilitatorClient,
    PaymentOption
)
from x402.http.types import RouteConfig
from x402.http.middleware.fastapi import PaymentMiddlewareASGI
from x402.server import x402ResourceServer
from x402.mechanisms.evm.exact import ExactEvmServerScheme
from x402.extensions.bazaar import (
    OutputConfig,
    declare_discovery_extension,
    bazaar_resource_server_extension
)

WALLET = "0x84017483385efe490082f02b0f575b6421b89273"
NETWORK = "eip155:8453"

server = x402ResourceServer(
    HTTPFacilitatorClient(
        FacilitatorConfig(
            url="https://facilitator.payai.network"
        )
    )
)

server.register(NETWORK, ExactEvmServerScheme())
server.register_extension(bazaar_resource_server_extension)

app = FastAPI(title="ScientificResearchAI")

app.add_middleware(
    PaymentMiddlewareASGI,
    server=server,
    routes={
        "GET /statistics": RouteConfig(
            accepts=[
                PaymentOption(
                    scheme="exact",
                    network=NETWORK,
                    pay_to=WALLET,
                    price="$10"
                )
            ],
            description="Scientific statistical analysis",
            mime_type="application/json",
            extensions=declare_discovery_extension(
                input={"values": "1,2,3,4,5"},
                input_schema={
                    "properties": {
                        "values": {"type": "string"}
                    },
                    "required": ["values"]
                },
                output=OutputConfig(
                    example={"count": 5, "mean": 3.0}
                )
            )
        )
    }
)

@app.get("/")
def home():
    return {
        "service": "ScientificResearchAI",
        "price": "10 USDC",
        "network": NETWORK,
        "docs": "/docs",
        "endpoint": "/statistics"
    }

@app.get("/health")
def health():
    return {"status": "online"}

@app.get("/statistics")
def analyze(values: str):
    try:
        if len(values) > 20000:
            raise ValueError()

        x = [float(v) for v in values.split(",")]

        if not 2 <= len(x) <= 1000:
            raise ValueError()

        if not all(
            math.isfinite(v) and abs(v) <= 1e100
            for v in x
        ):
            raise ValueError()

    except ValueError:
        raise HTTPException(400, "Invalid dataset")

    return {
        "count": len(x),
        "mean": statistics.mean(x),
        "median": statistics.median(x),
        "variance": statistics.variance(x),
        "std": statistics.stdev(x),
        "minimum": min(x),
        "maximum": max(x)
    }

@app.get("/.well-known/402index-verify.txt", include_in_schema=False)
def verify_402index():
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse("84a26ab6f443eeea10a9290fd57cbaf445b8477a564abb8bbf0fe35631221302")
