"""Geotab API client wrapper."""

import os
import mygeotab
from dotenv import load_dotenv

load_dotenv()


class GeotabClient:
    def __init__(self):
        self.api = mygeotab.API(
            username=os.environ["GEOTAB_USERNAME"],
            password=os.environ["GEOTAB_PASSWORD"],
            database=os.environ.get("GEOTAB_DATABASE", "DemoDB"),
            server=os.environ.get("GEOTAB_SERVER", "my.geotab.com"),
        )

    def authenticate(self):
        self.api.authenticate()
        return self

    def get(self, type_name, **search_params):
        """Fetch entities from Geotab API.

        Args:
            type_name: Entity type (Device, Trip, ExceptionEvent, etc.)
            **search_params: Search parameters passed to the API.

        Returns:
            List of entity dicts.
        """
        if search_params:
            return self.api.get(type_name, **search_params)
        return self.api.get(type_name)
