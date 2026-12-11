# CareLine API

Base URL while developing: `http://127.0.0.1:5000`. All paths start with `/api/v1`. Requests and responses are JSON (`Content-Type: application/json`). No login yet: staff login comes in a later week, so every endpoint is open for now.

Keep this file up to date: the Flutter app and the Postman collection (`docs/week6/careline.postman_collection.json`) both rely on it.

## Endpoints

| Method and path | Purpose | Success | Errors | Requirement |
| --- | --- | --- | --- | --- |
| `GET /api/v1/services` | List active services | 200 | | FR-01 |
| `POST /api/v1/services` | Add a service | 201 | 400, 409, 422 | FR-07 |
| `GET /api/v1/services/{id}` | One service | 200 | 404 | FR-07 |
| `PATCH /api/v1/services/{id}` | Rename, change minutes, switch on or off | 200 | 400, 404, 409, 422 | FR-07 |
| `GET /api/v1/tickets?status=waiting` | List tickets, filtered and paged | 200 | 400 | FR-03, FR-08 |
| `POST /api/v1/tickets` | Join the queue | 201 | 400, 409, 422 | FR-01, FR-05 |
| `GET /api/v1/tickets/{id}` | One ticket with its position | 200 | 404 | FR-02 |
| `PATCH /api/v1/tickets/{id}` | Change status (call, serve, no-show, leave) | 200 | 404, 409, 422 | FR-04, FR-06 |
| `DELETE /api/v1/tickets/{id}` | Remove a mistaken ticket | 204 | 404 | FR-11 |
| `POST /api/v1/services/{id}/call-next` | Call the next waiting ticket for a service | 200 | 404, 409 | FR-04 |

## Conventions

- **Errors** always look the same, with the right status code: `{"title": "...", "status": 422, "errors": {"field": "message"}}`. `errors` appears only for 422. A wrong URL (404), a wrong method (405) and a server problem (500) use this shape too.
- **Status codes:** 400 the request cannot be read (not JSON, unknown query value); 404 no such thing; 405 wrong method; 409 valid request that conflicts with the current state; 422 valid JSON with wrong values.
- **Dates** are ISO 8601 strings with a time zone. **Keys** are snake_case.
- **Ticket** fields: `id`, `status`, `service_id`, `service`, `priority`, `position`, `in_line`, `created_at`, `called_at`.
- **Queue order** everywhere: priority lane first, then oldest first, then lowest id.

---

### GET /api/v1/services

List the **active** services, ordered by id.

No parameters.

**Success**

Response: **200 OK**

```json
[
  {
    "active": true,
    "avg_minutes": 15,
    "id": 1,
    "name": "Urinalysis"
  },
  {
    "active": true,
    "avg_minutes": 15,
    "id": 2,
    "name": "Blood test"
  },
  {
    "active": true,
    "avg_minutes": 15,
    "id": 3,
    "name": "Vaccinations"
  }
]
```

**Error: wrong method**

Request body:

```json
{}
```

Response: **405 Method Not Allowed**

```json
{
  "status": 405,
  "title": "Method Not Allowed"
}
```

---

### POST /api/v1/services

Add a service (FR-07).

**Body** (JSON): `name` (required, 1 to 60 characters, unique), `avg_minutes` (whole number above 0, default 15).

**Success**

Request body:

```json
{
  "name": "ECG",
  "avg_minutes": 20
}
```

Response: **201 Created** · `Location: /api/v1/services/4`

```json
{
  "active": true,
  "avg_minutes": 20,
  "id": 4,
  "name": "ECG"
}
```

**Error: name already used**

Request body:

```json
{
  "name": "ECG",
  "avg_minutes": 20
}
```

Response: **409 Conflict**

```json
{
  "status": 409,
  "title": "A service with that name already exists."
}
```

**Error: invalid values**

Request body:

```json
{
  "name": "",
  "avg_minutes": 0
}
```

Response: **422 Unprocessable Entity**

```json
{
  "errors": {
    "avg_minutes": "Must be a whole number greater than zero.",
    "name": "Required, 1 to 60 characters."
  },
  "status": 422,
  "title": "Invalid service."
}
```

---

### GET /api/v1/services/{id}

One service, active or not.

**Path:** `id` (integer).

**Success**

Response: **200 OK**

```json
{
  "active": true,
  "avg_minutes": 15,
  "id": 1,
  "name": "Urinalysis"
}
```

**Error: no such service**

Response: **404 Not Found**

```json
{
  "status": 404,
  "title": "Not Found"
}
```

---

### PATCH /api/v1/services/{id}

Rename a service, change its average minutes, or switch it on or off (FR-07). Send only the fields you want to change.

**Path:** `id` (integer). **Body** (JSON): any of `name`, `avg_minutes`, `active` (true or false).

**Success**

Request body:

```json
{
  "avg_minutes": 25,
  "active": true
}
```

Response: **200 OK**

```json
{
  "active": true,
  "avg_minutes": 25,
  "id": 4,
  "name": "ECG"
}
```

**Error: invalid value**

Request body:

```json
{
  "avg_minutes": "soon"
}
```

Response: **422 Unprocessable Entity**

```json
{
  "errors": {
    "avg_minutes": "Must be a whole number greater than zero."
  },
  "status": 422,
  "title": "Invalid service."
}
```

---

### GET /api/v1/tickets

List tickets with one status, in queue order: priority lane first, then oldest first. Always limited and paged.

**Query:** `status` (`waiting` by default; one of `waiting`, `called`, `served`, `no-show`, `left`), `service_id` (optional integer), `limit` (1 to 100, default 20), `offset` (0 or more, default 0).

**Success**

Response: **200 OK**

```json
{
  "items": [
    {
      "called_at": null,
      "created_at": "2026-12-11T06:50:19.163440+08:00",
      "id": 1,
      "in_line": 2,
      "position": 1,
      "priority": false,
      "service": "Urinalysis",
      "service_id": 1,
      "status": "waiting"
    },
    {
      "called_at": null,
      "created_at": "2026-12-11T06:50:19.179763+08:00",
      "id": 2,
      "in_line": 2,
      "position": 2,
      "priority": false,
      "service": "Urinalysis",
      "service_id": 1,
      "status": "waiting"
    }
  ],
  "limit": 2,
  "offset": 0,
  "total": 2
}
```

**Error: unknown status**

Response: **400 Bad Request**

```json
{
  "status": 400,
  "title": "Unknown status 'nope'."
}
```

---

### POST /api/v1/tickets

Join the queue (FR-01, FR-05). A person who already has a waiting or called ticket for the same service gets **409**. The patient's name and email are stored but never returned by the API.

**Body** (JSON): `name` (required, up to 60 characters), `email` (required, valid, up to 120), `service_id` (required integer of an active service), `priority` (optional true or false).

**Success**

Request body:

```json
{
  "name": "Ana",
  "email": "ana@school.edu",
  "service_id": 1,
  "priority": false
}
```

Response: **201 Created** · `Location: /api/v1/tickets/2`

```json
{
  "called_at": null,
  "created_at": "2026-12-11T06:50:19.179763+08:00",
  "id": 2,
  "in_line": 2,
  "position": 2,
  "priority": false,
  "service": "Urinalysis",
  "service_id": 1,
  "status": "waiting"
}
```

**Error: invalid values**

Request body:

```json
{
  "name": "",
  "email": "ana",
  "service_id": 99
}
```

Response: **422 Unprocessable Entity**

```json
{
  "errors": {
    "email": "Enter a valid email address.",
    "name": "Required, up to 60 characters.",
    "service_id": "No such service."
  },
  "status": 422,
  "title": "Invalid ticket."
}
```

**Error: already in line for that service**

Request body:

```json
{
  "name": "Ana",
  "email": "ana@school.edu",
  "service_id": 1
}
```

Response: **409 Conflict**

```json
{
  "status": 409,
  "title": "You already have an active ticket for this service."
}
```

**Error: body is not JSON**

Request body:

```json
hello
```

Response: **400 Bad Request**

```json
{
  "status": 400,
  "title": "Body must be a JSON object."
}
```

---

### GET /api/v1/tickets/{id}

One ticket with its current position in line (FR-02). `position` and `in_line` are `null` unless the status is `waiting`.

**Path:** `id` (integer).

**Success**

Response: **200 OK**

```json
{
  "called_at": null,
  "created_at": "2026-12-11T06:50:19.179763+08:00",
  "id": 2,
  "in_line": 2,
  "position": 2,
  "priority": false,
  "service": "Urinalysis",
  "service_id": 1,
  "status": "waiting"
}
```

**Error: no such ticket**

Response: **404 Not Found**

```json
{
  "status": 404,
  "title": "Not Found"
}
```

---

### PATCH /api/v1/tickets/{id}

Change a ticket's status (FR-04, FR-06). Allowed changes: `waiting` to `called` or `left`; `called` to `served`, `no-show`, `waiting` or `left`. Anything else is **409**.

**Path:** `id` (integer). **Body** (JSON): `status` (required).

**Success: call the ticket**

Request body:

```json
{
  "status": "called"
}
```

Response: **200 OK**

```json
{
  "called_at": "2026-12-11T06:50:19.245094+08:00",
  "created_at": "2026-12-11T06:50:19.179763+08:00",
  "id": 2,
  "in_line": null,
  "position": null,
  "priority": false,
  "service": "Urinalysis",
  "service_id": 1,
  "status": "called"
}
```

**Error: not an allowed change**

Request body:

```json
{
  "status": "called"
}
```

Response: **409 Conflict**

```json
{
  "status": 409,
  "title": "Cannot go from called to called."
}
```

**Error: unknown status**

Request body:

```json
{
  "status": "teleported"
}
```

Response: **422 Unprocessable Entity**

```json
{
  "errors": {
    "status": "Must be one of ['called', 'left', 'no-show', 'served', 'waiting']."
  },
  "status": 422,
  "title": "Invalid change."
}
```

---

### DELETE /api/v1/tickets/{id}

Permanently remove a ticket created by mistake (FR-11).

**Path:** `id` (integer).

**Success**

Response: **204 No Content**

**Error: already deleted**

Response: **404 Not Found**

```json
{
  "status": 404,
  "title": "Not Found"
}
```

---

### POST /api/v1/services/{id}/call-next

Call the next waiting ticket for a service, priority lane first (FR-04). Uses `FOR UPDATE SKIP LOCKED`, so two staff members who press it at once get two different tickets.

**Path:** `id` (integer). No body.

**Success**

Response: **200 OK**

```json
{
  "called_at": "2026-12-11T06:50:19.263765+08:00",
  "created_at": "2026-12-11T06:50:19.163440+08:00",
  "id": 1,
  "in_line": null,
  "position": null,
  "priority": false,
  "service": "Urinalysis",
  "service_id": 1,
  "status": "called"
}
```

**Error: nobody is waiting**

Response: **409 Conflict**

```json
{
  "status": 409,
  "title": "No one is waiting for this service."
}
```

**Error: no such service**

Response: **404 Not Found**

```json
{
  "status": 404,
  "title": "Not Found"
}
```

