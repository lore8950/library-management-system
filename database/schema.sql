CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'student') DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS books (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(100) NOT NULL,
    isbn VARCHAR(20) UNIQUE,
    quantity INT DEFAULT 1,
    available INT DEFAULT 1,
    category VARCHAR(50),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS borrowing (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    book_id INT NOT NULL,
    borrow_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    return_date DATETIME NULL,
    status ENUM('borrowed', 'returned') DEFAULT 'borrowed',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO users (username, email, password, role) VALUES 
('admin', 'admin@library.com', 'admin123', 'admin');

INSERT INTO books (title, author, isbn, quantity, available, category, description) VALUES
('The Great Gatsby', 'F. Scott Fitzgerald', '978-0-7432-7356-5', 5, 5, 'Fiction', 'A classic American novel set in the Jazz Age.'),
('To Kill a Mockingbird', 'Harper Lee', '978-0-06-112008-4', 3, 3, 'Fiction', 'A gripping tale of racial injustice and childhood innocence.'),
('1984', 'George Orwell', '978-0-451-52493-2', 4, 4, 'Dystopian', 'A dystopian novel depicting totalitarianism.'),
('Pride and Prejudice', 'Jane Austen', '978-0-14-143951-8', 6, 6, 'Romance', 'A romantic novel of manners and marriage.'),
('The Catcher in the Rye', 'J.D. Salinger', '978-0-316-76948-0', 2, 2, 'Fiction', 'A story of teenage alienation and angst.');

CREATE INDEX idx_username ON users(username);
CREATE INDEX idx_book_title ON books(title);
CREATE INDEX idx_book_author ON books(author);
CREATE INDEX idx_borrowing_user ON borrowing(user_id);
CREATE INDEX idx_borrowing_book ON borrowing(book_id);
CREATE INDEX idx_borrowing_status ON borrowing(status);
