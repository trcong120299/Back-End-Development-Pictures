from . import app
import os
import json
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "pictures.json")
data: list = json.load(open(json_url))

######################################################################
# RETURN HEALTH OF THE APP
######################################################################


@app.route("/health")
def health():
    return jsonify(dict(status="OK")), 200

######################################################################
# COUNT THE NUMBER OF PICTURES
######################################################################


@app.route("/count")
def count():
    """return length of data"""
    if data:
        return jsonify(length=len(data)), 200

    return {"message": "Internal server error"}, 500


######################################################################
# GET ALL PICTURES
######################################################################
@app.route("/picture", methods=["GET"])
def get_pictures():
    return jsonify(data)

######################################################################
# GET A PICTURE
######################################################################


@app.route("/picture/<int:id>", methods=["GET"])
def get_picture_by_id(id):
    picture = next((pic for pic in data if pic['id'] == id), None)
    
    if picture:
        return jsonify(picture), 200
    else:
        abort(404, description=f"Picture with ID {id} not found.")


######################################################################
# CREATE A PICTURE
######################################################################
@app.route("/picture", methods=["POST"])
def create_picture():
    # Extract picture data from request body
    picture_data = request.get_json()
    
    # Check if id is provided in the request body
    if 'id' in picture_data:
        pic_id = picture_data['id']
        
        # Check if a picture with this id already exists
        existing_picture = next((pic for pic in data if pic['id'] == pic_id), None)
        
        if existing_picture:
            # Picture with this id already exists, return 302
            return jsonify({"Message": f"picture with id {pic_id} already present"}), 302
    else:
        # Auto-generate new id (max id + 1, or 1 if list is empty)
        pic_id = max([pic['id'] for pic in data], default=0) + 1
    
    # Create new picture object
    new_picture = {
        'id': pic_id,
        'pic_url': picture_data.get('pic_url'),
        'description': picture_data.get('description'),
        'event_country': picture_data.get('event_country'),
        'event_state': picture_data.get('event_state'),
        'event_city': picture_data.get('event_city'),
        'event_date': picture_data.get('event_date')
    }
    
    # Append to the data list
    data.append(new_picture)
    
    # Return success response
    return jsonify(new_picture), 201

######################################################################
# UPDATE A PICTURE
######################################################################


@app.route("/picture/<int:id>", methods=["PUT"])
def update_picture(id):
    picture_data = request.get_json()
    
    # Find the picture in the data list
    existing_picture = next((pic for pic in data if pic['id'] == id), None)
    
    # If the picture does not exist, return 404
    if not existing_picture:
        return jsonify({"message": "picture not found"}), 404
    
    # Update the existing picture with incoming data
    existing_picture['pic_url'] = picture_data.get('pic_url', existing_picture.get('pic_url'))
    existing_picture['description'] = picture_data.get('description', existing_picture.get('description'))
    existing_picture['event_country'] = picture_data.get('event_country', existing_picture.get('event_country'))
    existing_picture['event_state'] = picture_data.get('event_state', existing_picture.get('event_state'))
    existing_picture['event_city'] = picture_data.get('event_city', existing_picture.get('event_city'))
    existing_picture['event_date'] = picture_data.get('event_date', existing_picture.get('event_date'))
    
    # Return the updated picture
    return jsonify(existing_picture), 200

######################################################################
# DELETE A PICTURE
######################################################################
@app.route("/picture/<int:id>", methods=["DELETE"])
def delete_picture(id):
    # Find the picture in the data list by id
    existing_picture = next((pic for pic in data if pic['id'] == id), None)
    
    # If the picture does not exist, return 404
    if not existing_picture:
        return jsonify({"message": "picture not found"}), 404
    
    # Delete the picture from the data list
    data.remove(existing_picture)
    
    # Return empty response with 204 No Content
    return '', 204
