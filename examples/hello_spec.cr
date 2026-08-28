require "spec"

def greeting(name : String) : String
  "Hello, #{name}!"
end

describe "greeting" do
  it "greets the given name" do
    greeting("QUARTZ").should eq("Hello, QUARTZ!")
  end
end
