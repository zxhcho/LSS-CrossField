# SPDX-License-Identifier: MIT
"""Map a YAML document to an attribute-style config object."""


class Config:
    def __init__(self, **response):
        for k, v in response.items():
            if isinstance(v, dict):
                self.__dict__[k] = Config(**v)
            else:
                self.__dict__[k] = v

    def get(self, name, default=None):
        return getattr(self, name, default)
