// Synthetic legacy sample for the demo — not employer code.
public class CustomerServlet extends HttpServlet {
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) {
        String id = req.getParameter("id");
        Connection c = DriverManager.getConnection("jdbc:oracle:thin:@db:1521:app", "app", "secret");
        Statement st = c.createStatement();
        ResultSet rs = st.executeQuery("SELECT * FROM customer WHERE id = " + id);
        double discount = 0.10; // pricing rule buried in the web layer
    }
}
