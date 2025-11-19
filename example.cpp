#include <iostream>
#include <vector>
#include <string>

class User {
public:
    std::string name;
    int age;

    void login() {
        std::cout << "User logged in" << std::endl;
    }
};

class Admin : public User {
public:
    void deleteUser(User* user) {
        std::cout << "User deleted" << std::endl;
    }
};

class PaymentProcessor {
private:
    std::string apiKey;

public:
    void processPayment(int amount) {
        std::cout << "Processing payment: " << amount << std::endl;
    }
};

int main() {
    User user;
    user.login();
    Admin admin;
    admin.deleteUser(&user);
    PaymentProcessor processor;
    processor.processPayment(100);
    return 0;
}
