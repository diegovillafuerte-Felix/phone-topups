import httpx
import os
import logging
from datetime import datetime, timedelta
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReloadlyService:
    def __init__(self):
        self.client_id = os.getenv("RELOADLY_CLIENT_ID")
        self.client_secret = os.getenv("RELOADLY_CLIENT_SECRET")
        self.is_sandbox = os.getenv("RELOADLY_SANDBOX", "false").lower() == "true"
        
        self.base_url = (
            "https://topups-sandbox.reloadly.com"
            if self.is_sandbox
            else "https://topups.reloadly.com"
        )
        self.auth_url = "https://auth.reloadly.com/oauth/token"
        
        self._access_token: Optional[str] = None
        self._token_expires_at: Optional[datetime] = None
        
        # Mexican carrier operator IDs (from Reloadly API)
        self.carrier_operator_ids = {
            "telcel": "298",           # Telcel Mexico Retail
            "telcel_packages": "302",  # Telcel Mexico Retail Bundles SL (Paquetes Amigo Sin Límite)
            "att": "295",              # AT&T Mexico Retail
            "movistar": "293",         # Movistar Mexico Retail
            "unefon": "299",           # Unefon Mexico Retail
        }

    async def get_access_token(self) -> str:
        """Get a valid access token, refreshing if necessary."""
        if self._access_token and self._token_expires_at and datetime.now() < self._token_expires_at:
            return self._access_token
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.auth_url,
                json={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "grant_type": "client_credentials",
                    "audience": self.base_url
                },
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code != 200:
                raise Exception(f"Failed to get access token: {response.text}")
            
            data = response.json()
            self._access_token = data["access_token"]
            self._token_expires_at = datetime.now() + timedelta(seconds=data.get("expires_in", 3600) - 60)
            
            return self._access_token

    def _get_headers(self, token: str) -> dict:
        """Get headers for API requests."""
        return {
            "Content-Type": "application/json",
            "Accept": "application/com.reloadly.topups-v1+json",
            "Authorization": f"Bearer {token}"
        }

    async def execute_topup(
        self,
        phone_number: str,
        carrier: str,
        amount: float,
        is_package: bool = False
    ) -> dict:
        """Execute a phone top-up."""
        token = await self.get_access_token()
        
        # Use package-specific operator for Telcel packages
        if carrier.lower() == "telcel" and is_package:
            operator_id = self.carrier_operator_ids.get("telcel_packages")
        else:
            operator_id = self.carrier_operator_ids.get(carrier.lower())
            
        if not operator_id:
            return {
                "success": False,
                "error": f"Unknown carrier: {carrier}"
            }
        
        # Clean phone number (remove any non-digit characters)
        clean_number = "".join(filter(str.isdigit, phone_number))
        
        # Mexican phone numbers should be 10 digits
        if len(clean_number) == 10:
            # Add country code if not present
            clean_number = clean_number
        elif len(clean_number) == 12 and clean_number.startswith("52"):
            clean_number = clean_number[2:]
        
        payload = {
            "operatorId": operator_id,
            "amount": str(amount),
            "useLocalAmount": False,  # Use Reloadly's fixed amounts
            "customIdentifier": f"topup-{datetime.now().strftime('%Y%m%d%H%M%S')}-{clean_number}",
            "recipientPhone": {
                "countryCode": "MX",
                "number": clean_number
            }
        }
        
        logger.info(f"📤 Topup Request: {payload}")
        logger.info(f"📍 URL: {self.base_url}/topups")
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/topups",
                    json=payload,
                    headers=self._get_headers(token)
                )
                
                response_text = response.text
                logger.info(f"📥 Response Status: {response.status_code}")
                logger.info(f"📥 Response Body: {response_text}")
                
                if response.status_code in [200, 201]:
                    data = response.json()
                    
                    # Check the transaction status in the response body
                    tx_status = data.get("status", "").upper() if data.get("status") else ""
                    delivered_amount = data.get("deliveredAmount", 0)
                    transaction_id = data.get("transactionId", "")
                    
                    logger.info(f"📋 Transaction ID: {transaction_id}, Status: {tx_status}, Delivered: {delivered_amount}")
                    
                    # Success if status contains SUCCESS/SUCCESSFUL, or COMPLETED, or has a transactionId with deliveredAmount > 0
                    # Also consider it success if status is not explicitly FAILED
                    is_failed = tx_status == "FAILED"
                    has_delivery = delivered_amount and float(delivered_amount) > 0
                    
                    if is_failed and not has_delivery:
                        # Transaction was processed but failed
                        error_msg = f"Transaction {tx_status}: {data.get('operatorName', 'Unknown')} - Delivered: {delivered_amount}"
                        logger.error(f"❌ Topup failed: {error_msg}")
                        return {
                            "success": False,
                            "error": error_msg,
                            "transaction_id": str(transaction_id),
                            "details": data
                        }
                    else:
                        # Consider it successful
                        logger.info(f"✅ Topup successful: Transaction ID {transaction_id}")
                        return {
                            "success": True,
                            "transaction_id": str(transaction_id),
                            "data": data
                        }
                else:
                    error_data = response.json() if response_text else {}
                    error_msg = error_data.get("message", f"API error: {response.status_code}")
                    logger.error(f"❌ Topup failed: {error_msg}")
                    logger.error(f"❌ Full error: {error_data}")
                    return {
                        "success": False,
                        "error": error_msg,
                        "details": error_data
                    }
        except Exception as e:
            logger.error(f"❌ Exception during topup: {str(e)}")
            return {
                "success": False,
                "error": f"Request failed: {str(e)}"
            }

    async def get_operators(self, country_code: str = "MX") -> list:
        """Get list of operators for a country."""
        token = await self.get_access_token()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/operators/countries/{country_code}",
                headers=self._get_headers(token)
            )
            
            if response.status_code == 200:
                return response.json()
            return []

    async def get_operator_by_id(self, operator_id: str) -> dict:
        """Get operator details by ID."""
        token = await self.get_access_token()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/operators/{operator_id}",
                headers=self._get_headers(token)
            )
            
            if response.status_code == 200:
                return response.json()
            return {}


# Singleton instance
reloadly_service = ReloadlyService()
