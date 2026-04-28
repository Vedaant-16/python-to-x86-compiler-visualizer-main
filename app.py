from flask import Flask, render_template, request, jsonify

from modules.lexer import tokenize_code, format_tokens_for_display
from modules.parser import validate_syntax, generate_parse_trees
from modules.semantic_analyzer import analyze_semantics
from modules.tac_generator import generate_tac
from modules.optimizer import optimize_tac
from modules.code_generator import generate_assembly

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/compile", methods=["POST"])
def compile_code():
    try:
        data = request.get_json()
        code = data.get("code", "").rstrip()

        if not code:
            return jsonify({
                "success": False,
                "error": "No code provided."
            })

        lines = code.splitlines()

        tokens = tokenize_code(lines)
        token_output = format_tokens_for_display(tokens)

        syntax_result = validate_syntax(lines)

        if not syntax_result["is_valid"]:
            return jsonify({
                "success": True,
                "tokens": token_output,
                "parsed": [syntax_result["error_message"]],
                "parse_tree": ["Skipped due to syntax error."],
                "semantic": ["Skipped due to syntax error."],
                "tac": ["Skipped due to syntax error."],
                "optimized_tac": ["Skipped due to syntax error."],
                "optimization_log": ["Skipped due to syntax error."],
                "assembly": ["Skipped due to syntax error."]
            })

        parse_tree_output = generate_parse_trees(lines)

        semantic_result = analyze_semantics(lines)

        if not semantic_result["is_valid"]:
            return jsonify({
                "success": True,
                "tokens": token_output,
                "parsed": syntax_result["messages"],
                "parse_tree": parse_tree_output,
                "semantic": [semantic_result["error_message"]],
                "tac": ["Skipped due to semantic error."],
                "optimized_tac": ["Skipped due to semantic error."],
                "optimization_log": ["Skipped due to semantic error."],
                "assembly": ["Skipped due to semantic error."]
            })

        tac_result = generate_tac(lines)

        if not tac_result["is_valid"]:
            return jsonify({
                "success": True,
                "tokens": token_output,
                "parsed": syntax_result["messages"],
                "parse_tree": parse_tree_output,
                "semantic": semantic_result["messages"],
                "tac": [tac_result["error_message"]],
                "optimized_tac": ["Skipped due to TAC error."],
                "optimization_log": ["Skipped due to TAC error."],
                "assembly": ["Skipped due to TAC error."]
            })

        optimizer_result = optimize_tac(tac_result["tac_lines"])
        assembly_output = generate_assembly(optimizer_result["optimized_tac"])

        return jsonify({
            "success": True,
            "tokens": token_output,
            "parsed": syntax_result["messages"],
            "parse_tree": parse_tree_output,
            "semantic": semantic_result["messages"],
            "tac": tac_result["tac_lines"],
            "optimized_tac": optimizer_result["optimized_tac"],
            "optimization_log": optimizer_result["optimization_log"],
            "assembly": assembly_output
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Server Error: {str(e)}"
        })


if __name__ == "__main__":
    app.run(debug=True)