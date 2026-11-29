import math

from flask import Flask, abort, redirect, render_template, request, url_for

from varasto import Varasto


def create_app():
    application = Flask(__name__)
    warehouses = {}
    next_warehouse_id = 1

    def render_index(error=None, status=200):
        return render_template("index.html", warehouses=warehouses.values(), error=error), status

    @application.get("/")
    def index():
        return render_index()

    @application.post("/warehouses")
    def create_warehouse():
        nonlocal next_warehouse_id
        name = request.form.get("name", "").strip()
        try:
            capacity = float(request.form.get("capacity", ""))
        except ValueError:
            return render_index("Capacity must be a positive number.", 400)

        if not name or not math.isfinite(capacity) or capacity <= 0:
            return render_index("Enter a name and a positive capacity.", 400)

        warehouse_id = next_warehouse_id
        next_warehouse_id += 1
        warehouses[warehouse_id] = {
            "id": warehouse_id,
            "name": name,
            "stock": Varasto(capacity),
        }
        return redirect(url_for("index"), code=303)

    @application.post("/warehouses/<int:warehouse_id>/<operation>")
    def update_stock(warehouse_id, operation):
        warehouse = warehouses.get(warehouse_id)
        if warehouse is None:
            abort(404)
        if operation not in ("add", "take"):
            abort(404)

        try:
            amount = float(request.form.get("amount", ""))
        except ValueError:
            return render_index("Amount must be a positive number.", 400)

        if not math.isfinite(amount) or amount <= 0:
            return render_index("Amount must be a positive number.", 400)

        if operation == "add":
            warehouse["stock"].lisaa_varastoon(amount)
        else:
            warehouse["stock"].ota_varastosta(amount)
        return redirect(url_for("index"), code=303)

    return application


app = create_app()


if __name__ == "__main__":
    app.run()
