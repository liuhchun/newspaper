import json
import os
import base64
from flask import Flask, request, jsonify
from datetime import datetime
from flask.json.provider import DefaultJSONProvider
from data_models import *
import requests

app = Flask(__name__)


