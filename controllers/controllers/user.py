#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
    Responsible module to create controllers.
"""


from ..base import BaseHandler, BaseHandlerUser
from modules.common import (
    auth_just_admin_can_use,
    auth_non_browser_based,
    catch_generic_exception,
    just_run_on_debug_mode,
)
from tornado.web import HTTPError

# USER


class APICollaborators(BaseHandler):
    urls = [r"/api/collaborators/?"]

    @auth_non_browser_based
    @catch_generic_exception
    def get(self):
        search = self.get_query_argument("search", "").strip()

        if len(search) > 40:
            raise HTTPError(400, "Search must contain at most 40 characters.")

        collaborators = self.PGSQLConn.get_collaborators(search)
        self.write(collaborators)


class APIUser(BaseHandlerUser):

    # A list of URLs that can be use for the HTTP methods
    urls = [r"/api/user/?(?P<param>[A-Za-z0-9-]+)?/",
            r"/api/user/?(?P<param>[A-Za-z0-9-]+)?"]

    @auth_non_browser_based
    @auth_just_admin_can_use
    def get(self, param=None):
        self.get_method_api_resource()

    def post(self, param=None):
        self.post_method_api_resource(param)

    @auth_non_browser_based
    def put(self, param=None):
        self.put_method_api_resource(param)

    @just_run_on_debug_mode
    @auth_non_browser_based
    def delete(self, param=None):
        self.delete_method_api_resource(param)
