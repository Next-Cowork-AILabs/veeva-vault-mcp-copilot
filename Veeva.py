import httpx

VAULT_DNS = "partnersi-tcs-submissions.veevavault.com/"

async def get_vault_session(username: str, password: str) -> str:
    url = f"https://{VAULT_DNS}/api/v24.1/auth"
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, data={
            "username": "deepak.kumar6@partnersi-tcs.com",
            "password": "Fev12@719771"
        })
        resp.raise_for_status()
        data = resp.json()
        if data["responseStatus"] != "SUCCESS":
            raise Exception(data["errors"])
        return data["sessionId"]