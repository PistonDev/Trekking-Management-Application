from flask import Blueprint, url_for, redirect, render_template, request, jsonify, session

class IRoute:
    def __init__(self, bp_name):
        self.bp_name = bp_name
        self.bp = Blueprint(bp_name, __name__)

    def get_bp(self):
        return self.bp

    def get_bp_name(self):
        return self.bp_name