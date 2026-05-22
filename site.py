from flask import Flask, render_template
 
app = Flask(__name__)

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/history_of_plazma')
def history_of_plazma():
    return render_template('history_of_plazma.html')

@app.route('/plazma')
def plazma():
    return render_template('plazma.html')

@app.route('/plazma_in_space')
def plazma_in_space():
    return render_template('plazma_in_space.html')

if __name__ == '__main__':
    app.run(debug=True)
