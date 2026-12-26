import requests
import xmltodict
from requests.models import Response
from requests.structures import CaseInsensitiveDict
from .exceptions import NotFound, HTTPError, NationNotFound, RegionNotFound
import time

NATION_API_SHARDS_URL_TEMPLATE = "https://www.nationstates.net/cgi-bin/api.cgi?nation={name}&q={shards}"
NATION_API_STANDARD_URL_TEMPLATE = "https://www.nationstates.net/cgi-bin/api.cgi?nation={name}"

REGION_API_SHARDS_URL_TEMPLATE = "https://www.nationstates.net/cgi-bin/api.cgi?region={name}&q={shards}"
REGION_API_STANDARD_URL_TEMPLATE = "https://www.nationstates.net/cgi-bin/api.cgi?region={name}"

class Api():
    _headers: dict[str, str] = {}

    def _handle_ratelimit(
        self, 
        response_headers: CaseInsensitiveDict,
    ) -> None:
        requests_remaining: int = int(response_headers.get('ratelimit-remaining'), 10)
        ratelimit_wait_time: int = int(response_headers.get('ratelimit-reset'), 30)

        if requests_remaining <= 5:
            time.sleep(ratelimit_wait_time)

    def _fetch_data(
        self,
        target_url: str,
        headers: dict[str, str] | None = None,
    ) -> dict[str, str | CaseInsensitiveDict | None]:
        """
        Fetches and parses data from a given NationStates API url.
        """
        # parses the request response to a dictionary
        def parse_response(r: Response) -> dict[str, str]:
            # postprocessor function used in xmltodict's psrsing
            def postprocessor(
                path,
                key: str,
                value: str
            ):
                try:
                    formatted_key: str = key.lower().strip().replace(" ", "_")
                    formatted_value: str = value
                    return formatted_key, formatted_value
                except (ValueError, TypeError):
                    return key, value

            return xmltodict.parse(
                r.text,
                postprocessor=postprocessor,
                attr_prefix="",
                cdata_key="text",
                dict_constructor=dict
            )

        request_headers: dict[str, str] = self._headers
        if headers:
            request_headers = self._headers | headers

        response: Response = requests.get(
            target_url,
            headers=request_headers,
        )

        resp_headers: CaseInsensitiveDict = response.headers
        resp_status_code: str = str(response.status_code)
        resp_content: dict[str, str] | None = parse_response(response) if resp_status_code == "200" else None

        self._handle_ratelimit(resp_headers)

        return dict(
            content=resp_content,
            headers=resp_headers,
            status=resp_status_code,
        )

    def _generate_shards_string(
        self,
        shards: list[str],
    ):
        return "+".join(shards)

    def set_base_headers(self, headers: dict[str, str]) -> None:
        self._headers = headers

class Region(Api):
    def __init__(
        self,
        region_name: str
    ):
        self.region_name: str = region_name

    def get_shards(
        self,
        shards: list[str] | None = None
    ):
        url: str = REGION_API_SHARDS_URL_TEMPLATE.format(name=self.region_name, shards=self._generate_shards_string(shards)) if shards is not None else REGION_API_STANDARD_URL_TEMPLATE.format(name=self.region_name)

        result: dict[str, str] = self._fetch_data(url)
        
        if result["status"] == "404":
            raise RegionNotFound(f"'{self.region_name}'")
        return result["content"]                           

class Nation(Api):
    def __init__(
        self,
        nation_name: str,
    ):
        self.nation_name: str = nation_name

    def get_shards(
        self,
        shards: list[str] | None = None,
    ) -> dict[str, str]:
        url: str = NATION_API_SHARDS_URL_TEMPLATE.format(name=self.nation_name, shards=self._generate_shards_string(shards)) if shards is not None else NATION_API_STANDARD_URL_TEMPLATE.format(name=self.nation_name)

        result: dict[str, str] = self._fetch_data(url)

        if result["status"] == "404":
            raise NationNotFound(f"'{self.nation_name}'")
        return result["content"]

class AwesomeNations():
    def __init__(
        self,
        user_agent: str
    ):
        self._wrapper_base_headers = {
            "user-agent": user_agent
        }

    def nation(self, nation_name: str) -> Nation:
        nationApiInstance: Nation = Nation(nation_name)
        nationApiInstance.set_base_headers(self._wrapper_base_headers)
        return nationApiInstance

    def region(self, region_name: str) -> Region:
        regionApiInstance: Region = Region(region_name)
        regionApiInstance.set_base_headers(self._wrapper_base_headers)
        return regionApiInstance

