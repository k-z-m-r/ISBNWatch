"""A minimal HTTP server that reports the scraper is running."""

import asyncio


async def _respond(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """Answer any request with `200 OK`, then close the connection.

    Args:
        reader: The connection's incoming stream.
        writer: The connection's outgoing stream.
    """
    # Wait for the end of the request's headers; their content doesn't matter.
    await reader.readuntil(b"\r\n\r\n")

    writer.write(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
    await writer.drain()

    writer.close()
    await writer.wait_closed()


async def start_health_server(port: int) -> asyncio.Server:
    """Start answering health checks on localhost.

    The server shares the scheduler's event loop, so it stops answering if the
    loop is blocked.

    Args:
        port: The port to listen on.

    Returns:
        The running server.
    """
    return await asyncio.start_server(_respond, host="127.0.0.1", port=port)
