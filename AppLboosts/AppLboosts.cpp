#include <boost/asio.hpp>
#include <iostream>
#include <set>
#include <memory>
#include <string>

using boost::asio::ip::tcp;

class ChatSession;
std::set<std::shared_ptr<ChatSession>> sessions;

class ChatSession : public std::enable_shared_from_this<ChatSession> {
public:
    ChatSession(tcp::socket socket) : socket_(std::move(socket)) {}

    void start() {
        sessions.insert(shared_from_this());
        read();
    }

    void deliver(const std::string& msg) {
        auto self(shared_from_this());
        boost::asio::async_write(socket_, boost::asio::buffer(msg),
            [this, self](boost::system::error_code, std::size_t) {});
    }

private:
    void read() {
        auto self(shared_from_this());
        socket_.async_read_some(boost::asio::buffer(data_, 1024),
            [this, self](boost::system::error_code ec, std::size_t length) {
                if (!ec) {
                    broadcast(std::string(data_, length));
                    read();
                }
                else {
                    sessions.erase(self);
                }
            });
    }

    void broadcast(const std::string& msg) {
        for (auto& s : sessions)
            s->deliver(msg);
    }

    tcp::socket socket_;
    char data_[1024];
};

class ChatServer {
public:
    ChatServer(boost::asio::io_context& io, short port)
        : acceptor_(io, tcp::endpoint(tcp::v4(), port)) {
        accept();
    }

private:
    void accept() {
        acceptor_.async_accept(
            [this](boost::system::error_code ec, tcp::socket socket) {
                if (!ec)
                    std::make_shared<ChatSession>(std::move(socket))->start();
                accept();
            });
    }

    tcp::acceptor acceptor_;
};

int main() {
    try {
        boost::asio::io_context io;
        ChatServer server(io, 5000);
        std::cout << "Chat server running on port 5000...\n";
        io.run();
    }
    catch (std::exception& e) {
        std::cerr << "Error: " << e.what() << "\n";
    }
}