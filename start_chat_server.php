<?php
/**
 * Start Chat Server Script
 * Launches the AI-powered WebSocket chat server
 */

require_once 'vendor/autoload.php';

use Ratchet\Server\IoServer;
use Ratchet\Http\HttpServer;
use Ratchet\WebSocket\WsServer;
use PenetrationTools\Chat\ChatServer;

echo "🚀 Starting AI-Powered Chat Server...\n";
echo "🔗 WebSocket Server will be available at: ws://localhost:8080\n";
echo "💬 AI Chat System: ACTIVE\n";
echo "🧠 Superintelligence: ENABLED\n";
echo "=" . str_repeat("=", 50) . "\n";

try {
    // Create the WebSocket server
    $server = IoServer::factory(
        new HttpServer(
            new WsServer(
                new ChatServer()
            )
        ),
        8080
    );

    echo "✅ Chat Server started successfully!\n";
    echo "📡 Listening on port 8080...\n";
    echo "🔄 Server is running. Press Ctrl+C to stop.\n";
    echo "=" . str_repeat("=", 50) . "\n";

    // Start the server
    $server->run();

} catch (Exception $e) {
    echo "❌ Error starting chat server: " . $e->getMessage() . "\n";
    echo "💡 Make sure port 8080 is available and PHP WebSocket extensions are installed.\n";
}
?> 