from fastmcp import FastMCP
import requests

# Create the MCP server. "Pharma Tools" is just the server's name.
mcp = FastMCP("Pharma Tools")


@mcp.tool()
def lookup_drug(drug_name: str) -> dict:
    """Look up the official FDA-approved drug label for a brand-name drug.

    Returns the manufacturer's label including indications, warnings,
    dosage instructions, and contraindications. Use this when the user
    asks what a drug is for, how to take it, what its warnings are,
    or any question about the official prescribing information.
    """
    url = f"https://api.fda.gov/drug/label.json?search=openfda.brand_name:{drug_name}&limit=1"
    response = requests.get(url)
    return response.json()


@mcp.tool()
def get_drug_adverse_events(drug_name: str, limit: int = 5) -> dict:
    """Look up real-world adverse event reports for a drug from the FDA FAERS database.

    Returns aggregated reports of side effects, adverse reactions, and outcomes
    that patients and providers have submitted to the FDA. Use this when the
    user asks what side effects people have actually experienced, how often a
    reaction occurs, what reactions have been reported, or about post-market
    safety signals. This is different from the official label, which only
    lists warnings the manufacturer documented at approval time.
    """
    url = (
        f"https://api.fda.gov/drug/event.json"
        f"?search=patient.drug.medicinalproduct:{drug_name}"
        f"&limit={limit}"
    )
    response = requests.get(url)
    return response.json()


# Entry point. When you run "python server.py", this kicks off the server.
if __name__ == "__main__":
    mcp.run()