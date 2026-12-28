import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "<h1>Katsetus</h1>"

app.run(debug=True)
